"""Verification service for contradiction detection and freshness enforcement."""
import re
from typing import  List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from difflib import SequenceMatcher

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.models.faq import FAQ
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.chatbot import Chatbot
from app.models.enums import ContentStatus
from app.services.retrieval import RetrievalResult
from app.core.config import settings


@dataclass
class VerificationResult:
    """Result of verification."""

    passed: bool
    answer: str
    citations: List[RetrievalResult]
    contradictions: List[Dict[str, Any]]
    freshness_warnings: List[Dict[str, Any]]
    escalation_required: bool
    escalation_reason: Optional[str] = None


@dataclass
class Contradiction:
    """Detected contradiction."""

    source1: RetrievalResult
    source2: RetrievalResult
    similarity: float
    details: str


class VerificationService:
    """Verification gate with contradiction detection and freshness enforcement."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def verify(
        self,
        chatbot_id: int,
        question: str,
        retrieval_results: List[RetrievalResult],
        llm_answer: Optional[str] = None,
    ) -> VerificationResult:
        """
        Verify retrieved content and LLM answer.

        Args:
            chatbot_id: Chatbot ID
            question: User question
            retrieval_results: Results from retrieval
            llm_answer: Optional LLM-generated answer to verify

        Returns:
            VerificationResult with verification status
        """
        chatbot = await self._get_chatbot(chatbot_id)

        # Check freshness
        freshness_warnings = await self._check_freshness(chatbot, retrieval_results)

        # Detect contradictions
        contradictions = await self._detect_contradictions(chatbot, retrieval_results)

        # Determine if we should use LLM answer or verbatim
        use_verbatim = False
        escalation_required = False
        escalation_reason = None

        # If no LLM provider or contradictions found, use verbatim
        if not chatbot or not self._has_llm_provider(chatbot):
            use_verbatim = True
            escalation_reason = "No LLM provider configured"
        elif contradictions and chatbot.enable_contradiction_detection:
            use_verbatim = True
            escalation_reason = "Contradictions detected in sources"
            escalation_required = True
        elif freshness_warnings and chatbot.enforce_freshness:
            use_verbatim = True
            escalation_reason = "Content freshness concerns"
            escalation_required = True
        elif not retrieval_results:
            use_verbatim = True
            escalation_reason = "No relevant content found"
            escalation_required = True

        # Select answer
        if use_verbatim or not llm_answer:
            answer = self._get_verbatim_answer(retrieval_results, question)
        else:
            answer = llm_answer

        # Final verification: check if answer is grounded in sources
        grounded = self._verify_grounding(answer, retrieval_results)

        if not grounded and not use_verbatim:
            answer = self._get_verbatim_answer(retrieval_results, question)
            escalation_required = True
            escalation_reason = "LLM answer not grounded in sources"

        return VerificationResult(
            passed=grounded or use_verbatim,
            answer=answer,
            citations=retrieval_results,
            contradictions=[self._contradiction_to_dict(c) for c in contradictions],
            freshness_warnings=freshness_warnings,
            escalation_required=escalation_required,
            escalation_reason=escalation_reason,
        )

    async def _get_chatbot(self, chatbot_id: int) -> Optional[Chatbot]:
        """Get chatbot."""
        result = await self.db.execute(
            select(Chatbot).where(Chatbot.id == chatbot_id)
        )
        return result.scalar_one_or_none()

    def _has_llm_provider(self, chatbot: Chatbot) -> bool:
        """Check if chatbot has LLM provider configured."""
        # This would check organization settings
        return True  # Simplified

    def _get_verbatim_answer(
        self, results: List[RetrievalResult], question: str
    ) -> str:
        """Get verbatim answer from top result."""
        if not results:
            return "I don't have information about that topic."

        top = results[0]
        # Return the answer/content directly with citation
        if top.source_type == "faq":
            return f"{top.content}\n\n[Source: {top.title}]"
        else:
            return f"{top.content[:500]}...\n\n[Source: {top.title}]"

    def _verify_grounding(
        self, answer: str, sources: List[RetrievalResult]
    ) -> bool:
        """Verify that answer is grounded in sources."""
        if not sources:
            return False

        # Simple check: answer should contain key terms from sources
        source_text = " ".join([s.content for s in sources]).lower()
        answer_lower = answer.lower()

        # Check for at least some overlap
        answer_words = set(re.findall(r"\w+", answer_lower))
        source_words = set(re.findall(r"\w+", source_text))

        if not answer_words:
            return False

        overlap = len(answer_words & source_words) / len(answer_words)
        return overlap > 0.3  # At least 30% word overlap

    async def _check_freshness(
        self, chatbot: Chatbot, results: List[RetrievalResult]
    ) -> List[Dict[str, Any]]:
        """Check content freshness."""
        warnings = []
        ttl_days = chatbot.content_ttl_days or settings.CONTENT_TTL_DAYS
        cutoff = datetime.now(timezone.utc) - timedelta(days=ttl_days)

        for result in results:
            if result.source_type == "faq":
                faq = await self.db.get(FAQ, result.source_id)
                if faq:
                    if faq.expires_at and faq.expires_at < datetime.now(timezone.utc):
                        warnings.append(
                            {
                                "source_id": result.source_id,
                                "source_type": "faq",
                                "title": result.title,
                                "warning": "Content has expired",
                                "expires_at": faq.expires_at.isoformat() if faq.expires_at else None,
                            }
                        )
                    elif faq.updated_at and faq.updated_at < cutoff:
                        warnings.append(
                            {
                                "source_id": result.source_id,
                                "source_type": "faq",
                                "title": result.title,
                                "warning": f"Content older than {ttl_days} days",
                                "last_updated": faq.updated_at.isoformat(),
                            }
                        )
            elif result.source_type == "knowledge_chunk":
                chunk = await self.db.get(KnowledgeChunk, result.source_id)
                if chunk:
                    if chunk.expires_at and chunk.expires_at < datetime.now(timezone.utc):
                        warnings.append(
                            {
                                "source_id": result.source_id,
                                "source_type": "knowledge_chunk",
                                "title": result.title,
                                "warning": "Content has expired",
                                "expires_at": chunk.expires_at.isoformat() if chunk.expires_at else None,
                            }
                        )
                    elif chunk.updated_at and chunk.updated_at < cutoff:
                        warnings.append(
                            {
                                "source_id": result.source_id,
                                "source_type": "knowledge_chunk",
                                "title": result.title,
                                "warning": f"Content older than {ttl_days} days",
                                "last_updated": chunk.updated_at.isoformat(),
                            }
                        )

        return warnings

    async def _detect_contradictions(
        self, chatbot: Chatbot, results: List[RetrievalResult]
    ) -> List[Contradiction]:
        """Detect contradictions between sources."""
        contradictions = []
        threshold = settings.CONTRADICTION_THRESHOLD

        for i, r1 in enumerate(results):
            for r2 in results[i + 1 :]:
                # Compare content similarity
                similarity = self._text_similarity(r1.content, r2.content)

                # High similarity but different answers might indicate contradiction
                # Low similarity with same question context might also indicate contradiction
                if similarity > threshold:
                    # Very similar content - check if they actually contradict
                    contradiction_score = self._check_contradiction(r1.content, r2.content)
                    if contradiction_score > 0.5:
                        contradictions.append(
                            Contradiction(
                                source1=r1,
                                source2=r2,
                                similarity=similarity,
                                details=f"Potential contradiction detected (score: {contradiction_score:.2f})",
                            )
                        )
                elif similarity < 0.3:
                    # Very different content for same query - might be contradictory
                    if self._same_topic(r1, r2, chatbot):
                        contradiction_score = self._check_contradiction(r1.content, r2.content)
                        if contradiction_score > 0.7:
                            contradictions.append(
                                Contradiction(
                                    source1=r1,
                                    source2=r2,
                                    similarity=similarity,
                                    details=f"Conflicting information detected (score: {contradiction_score:.2f})",
                                )
                            )

        return contradictions

    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using SequenceMatcher."""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

    def _same_topic(self, r1: RetrievalResult, r2: RetrievalResult, chatbot: Chatbot) -> bool:
        """Check if two results are about the same topic."""
        # Simple check: same category or overlapping keywords
        if r1.category and r2.category and r1.category == r2.category:
            return True

        # Check keyword overlap
        words1 = set(re.findall(r"\w+", r1.content.lower()))
        words2 = set(re.findall(r"\w+", r2.content.lower()))
        if words1 and words2:
            overlap = len(words1 & words2) / min(len(words1), len(words2))
            return overlap > 0.3

        return False

    def _check_contradiction(self, text1: str, text2: str) -> float:
        """Heuristic check for contradiction between two texts."""
        # Look for negation patterns
        negation_patterns = [
            r"\bnot\b",
            r"\bno\b",
            r"\bnever\b",
            r"\bcannot\b",
            r"\bcan't\b",
            r"\bwon't\b",
            r"\bdon't\b",
            r"\bdoesn't\b",
            r"\bisn't\b",
            r"\baren't\b",
            r"\bfalse\b",
            r"\bincorrect\b",
            r"\bwrong\b",
            r"\bopposite\b",
            r"\bcontrary\b",
        ]

        text1_lower = text1.lower()
        text2_lower = text2.lower()

        # Check if one has negation and other doesn't for similar concepts
        score = 0.0

        # Extract key phrases (sentences with key terms)
        sentences1 = re.split(r"[.!?]+", text1)
        sentences2 = re.split(r"[.!?]+", text2)

        for s1 in sentences1:
            for s2 in sentences2:
                sim = SequenceMatcher(None, s1.lower().strip(), s2.lower().strip()).ratio()
                if sim > 0.6:  # Similar sentences
                    # Check for negation in one but not other
                    has_neg1 = any(re.search(p, s1.lower()) for p in negation_patterns)
                    has_neg2 = any(re.search(p, s2.lower()) for p in negation_patterns)
                    if has_neg1 != has_neg2:
                        score = max(score, 0.8)

        return score

    def _contradiction_to_dict(self, c: Contradiction) -> Dict[str, Any]:
        """Convert contradiction to dict."""
        return {
            "source1": {
                "id": c.source1.source_id,
                "type": c.source1.source_type,
                "title": c.source1.title,
            },
            "source2": {
                "id": c.source2.source_id,
                "type": c.source2.source_type,
                "title": c.source2.title,
            },
            "similarity": c.similarity,
            "details": c.details,
        }