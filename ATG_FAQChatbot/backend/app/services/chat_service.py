"""Chat service integrating retrieval, verification, and synthesis."""
from typing import  List, Optional
from dataclasses import dataclass
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.models.chat import ChatSession, ChatMessage, MessageRole, Citation
from app.models.chatbot import Chatbot
from app.models.widget_key import WidgetKey
from app.models.faq import FAQ
from app.models.knowledge_chunk import KnowledgeChunk
from app.services.retrieval import RetrievalService, RetrievalResult
from app.services.verification import VerificationService, VerificationResult
from app.services.synthesis_service import SynthesisService, SynthesisResult
from app.core.config import settings


@dataclass
class ChatResult:
    """Result of chat processing."""

    session_id: int
    message: ChatMessage
    citations: List[Citation]
    verification: VerificationResult
    synthesis: SynthesisResult


class ChatService:
    """Service for chat operations with RAG, verification, and synthesis."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.retrieval = RetrievalService(db)
        self.verification = VerificationService(db)
        self.synthesis = SynthesisService()

    async def process_message(
        self,
        chatbot_id: int,
        user_id: Optional[int],
        message: str,
        session_id: Optional[int] = None,
        widget_key_id: Optional[int] = None,
        stream: bool = False,
    ) -> ChatResult:
        """
        Process a chat message and generate AI response with citations.

        Args:
            chatbot_id: Chatbot ID
            user_id: User ID (None for widget chats)
            message: User message
            session_id: Existing session ID (optional)
            widget_key_id: Widget key ID (for widget chats)
            stream: Whether to stream response

        Returns:
            ChatResult with session, message, citations, and verification
        """
        # Get or create session
        session = await self._get_or_create_session(
            chatbot_id, user_id, session_id, widget_key_id
        )

        # Save user message
        user_message = ChatMessage(
            session_id=session.id,
            role=MessageRole.USER,
            content=message,
        )
        self.db.add(user_message)
        await self.db.flush()

        # Get conversation history
        history = await self._get_conversation_history(session.id)

        # Get chatbot for settings
        chatbot_result = await self.db.execute(
            select(Chatbot).where(Chatbot.id == chatbot_id)
        )
        chatbot = chatbot_result.scalar_one()

        # Search relevant content
        retrieval_results = await self.retrieval.search(
            chatbot_id=chatbot_id,
            query=message,
            limit=chatbot.max_results or settings.MAX_SEARCH_RESULTS,
            retrieval_mode=chatbot.retrieval_mode,
        )

        # Convert to format for synthesis
        context = [
            RetrievalResult(
                id=r.id,
                content=r.content,
                title=r.title,
                source_type=r.source_type,
                source_id=r.source_id,
                score=r.score,
                metadata=r.metadata,
                category=r.category,
                tags=r.tags,
            )
            for r in retrieval_results
        ]

        # Generate AI response
        if stream:
            # For streaming, we'll use the non-streaming version for now
            # and return the full result
            pass

        synthesis_result = await self.synthesis.generate(
            question=message,
            context=context,
            conversation_history=history,
            chatbot_name=chatbot.name,
            chatbot_prompt=chatbot.system_prompt,
        )

        # Verify the response
        verification_result = await self.verification.verify(
            chatbot_id=chatbot_id,
            question=message,
            retrieval_results=context,
            llm_answer=synthesis_result.content if synthesis_result.provider != "none" else None,
        )

        # Use verified answer
        final_answer = verification_result.answer

        # Save assistant message
        assistant_message = ChatMessage(
            session_id=session.id,
            role=MessageRole.ASSISTANT,
            content=final_answer,
            model_used=synthesis_result.model,
            retrieval_method=chatbot.retrieval_mode,
            retrieval_results=[{"id": r.id, "source_type": r.source_type, "score": r.score} for r in retrieval_results],
            verification_passed=verification_result.passed,
            contradiction_detected=len(verification_result.contradictions) > 0,
        )
        self.db.add(assistant_message)
        await self.db.flush()

        # Create citations
        citations = []
        for i, r in enumerate(retrieval_results):
            relevance = r.score
            citation = Citation(
                message_id=assistant_message.id,
                faq_id=r.source_id if r.source_type == "faq" else None,
                knowledge_chunk_id=r.source_id if r.source_type == "knowledge_chunk" else None,
                relevance_score=relevance,
                snippet=r.content[:500],
                source_type=r.source_type,
            )
            self.db.add(citation)
            citations.append(citation)

        # Update session timestamp
        session.updated_at = func.now()

        # Update session title from first message if not set
        if not session.title and user_message.content:
            session.title = user_message.content[:100]

        await self.db.commit()
        await self.db.refresh(assistant_message)
        await self.db.refresh(session)

        # Load citations for response
        for citation in citations:
            await self.db.refresh(citation)

        return ChatResult(
            session_id=session.id,
            message=assistant_message,
            citations=citations,
            verification=verification_result,
            synthesis=synthesis_result,
        )

    async def process_message_stream(
        self,
        chatbot_id: int,
        user_id: Optional[int],
        message: str,
        session_id: Optional[int] = None,
        widget_key_id: Optional[int] = None,
    ):
        """
        Process a chat message and stream AI response.

        Yields:
            Chunks of the response as they are generated
        """
        # Get or create session
        session = await self._get_or_create_session(
            chatbot_id, user_id, session_id, widget_key_id
        )

        # Save user message
        user_message = ChatMessage(
            session_id=session.id,
            role=MessageRole.USER,
            content=message,
        )
        self.db.add(user_message)
        await self.db.flush()

        # Get conversation history
        history = await self._get_conversation_history(session.id)

        # Get chatbot
        chatbot_result = await self.db.execute(
            select(Chatbot).where(Chatbot.id == chatbot_id)
        )
        chatbot = chatbot_result.scalar_one()

        # Search relevant content
        retrieval_results = await self.retrieval.search(
            chatbot_id=chatbot_id,
            query=message,
            limit=chatbot.max_results or settings.MAX_SEARCH_RESULTS,
            retrieval_mode=chatbot.retrieval_mode,
        )

        context = [
            RetrievalResult(
                id=r.id,
                content=r.content,
                title=r.title,
                source_type=r.source_type,
                source_id=r.source_id,
                score=r.score,
                metadata=r.metadata,
                category=r.category,
                tags=r.tags,
            )
            for r in retrieval_results
        ]

        # Stream response
        full_content = ""
        async for chunk in self.synthesis.stream_generate(
            question=message,
            context=context,
            conversation_history=history,
            chatbot_name=chatbot.name,
            chatbot_prompt=chatbot.system_prompt,
        ):
            full_content += chunk
            yield chunk

        # After streaming, verify and save
        synthesis_result = SynthesisResult(
            content=full_content,
            provider=self.synthesis.provider,
            model="streaming",
        )

        verification_result = await self.verification.verify(
            chatbot_id=chatbot_id,
            question=message,
            retrieval_results=context,
            llm_answer=synthesis_result.content if synthesis_result.provider != "none" else None,
        )

        # Use verified answer (may differ from streamed if verification fails)
        final_answer = verification_result.answer

        # Save assistant message
        assistant_message = ChatMessage(
            session_id=session.id,
            role=MessageRole.ASSISTANT,
            content=final_answer,
            model_used=synthesis_result.model,
            retrieval_method=chatbot.retrieval_mode,
            retrieval_results=[{"id": r.id, "source_type": r.source_type, "score": r.score} for r in retrieval_results],
            verification_passed=verification_result.passed,
            contradiction_detected=len(verification_result.contradictions) > 0,
        )
        self.db.add(assistant_message)
        await self.db.flush()

        # Create citations
        citations = []
        for r in retrieval_results:
            relevance = r.score
            citation = Citation(
                message_id=assistant_message.id,
                faq_id=r.source_id if r.source_type == "faq" else None,
                knowledge_chunk_id=r.source_id if r.source_type == "knowledge_chunk" else None,
                relevance_score=relevance,
                snippet=r.content[:500],
                source_type=r.source_type,
            )
            self.db.add(citation)
            citations.append(citation)

        session.updated_at = func.now()
        if not session.title:
            session.title = message[:100]

        await self.db.commit()

        # Yield final metadata
        yield {
            "type": "metadata",
            "session_id": session.id,
            "message_id": assistant_message.id,
            "citations": [
                {
                    "source_type": c.source_type,
                    "source_id": c.faq_id or c.knowledge_chunk_id,
                    "relevance_score": c.relevance_score,
                }
                for c in citations
            ],
            "verification": {
                "passed": verification_result.passed,
                "escalation_required": verification_result.escalation_required,
                "escalation_reason": verification_result.escalation_reason,
            },
        }

    async def _get_or_create_session(
        self,
        chatbot_id: int,
        user_id: Optional[int],
        session_id: Optional[int],
        widget_key_id: Optional[int],
    ) -> ChatSession:
        """Get existing session or create new one."""
        if session_id:
            result = await self.db.execute(
                select(ChatSession).where(
                    ChatSession.id == session_id,
                    ChatSession.chatbot_id == chatbot_id,
                )
            )
            session = result.scalar_one_or_none()
            if session:
                return session

        # Create new session
        session = ChatSession(
            chatbot_id=chatbot_id,
            user_id=user_id,
            widget_key_id=widget_key_id,
            title=None,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def _get_conversation_history(
        self, session_id: int, limit: int = 10
    ) -> List[dict]:
        """Get recent conversation history for context."""
        result = await self.db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )
        messages = list(reversed(result.scalars().all()))

        return [
            {"role": msg.role.value, "content": msg.content}
            for msg in messages
        ]

    async def get_session(
        self, session_id: int, chatbot_id: int
    ) -> Optional[ChatSession]:
        """Get chat session by ID."""
        result = await self.db.execute(
            select(ChatSession)
            .options(
                selectinload(ChatSession.messages).selectinload(ChatMessage.citations)
            )
            .where(
                ChatSession.id == session_id,
                ChatSession.chatbot_id == chatbot_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_sessions(
        self,
        chatbot_id: int,
        user_id: Optional[int] = None,
        widget_key_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[ChatSession]:
        """List chat sessions."""
        stmt = select(ChatSession).where(ChatSession.chatbot_id == chatbot_id)

        if user_id:
            stmt = stmt.where(ChatSession.user_id == user_id)
        if widget_key_id:
            stmt = stmt.where(ChatSession.widget_key_id == widget_key_id)

        stmt = stmt.order_by(ChatSession.updated_at.desc()).offset(skip).limit(limit)

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete_session(self, session: ChatSession) -> None:
        """Delete a chat session."""
        await self.db.delete(session)
        await self.db.commit()