"""Retrieval service with PostgreSQL FTS and TF-IDF fallback."""
import re
import math
from typing import  List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from collections import Counter

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, func, and_, or_
from sqlalchemy.orm import selectinload

from app.models.faq import FAQ
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.chatbot import Chatbot
from app.models.enums import ContentStatus
from app.core.config import settings


@dataclass
class RetrievalResult:
    """Result from retrieval."""

    id: int
    content: str
    title: str
    source_type: str  # faq, knowledge_chunk
    source_id: int
    score: float
    metadata: Dict[str, Any]
    category: Optional[str] = None
    tags: Optional[str] = None


class TFIDFVectorizer:
    """Simple TF-IDF vectorizer with character n-grams."""

    def __init__(self, ngram_range: Tuple[int, int] = (2, 5), max_features: int = 10000):
        self.ngram_range = ngram_range
        self.max_features = max_features
        self.vocabulary: Dict[str, int] = {}
        self.idf: Dict[int, float] = {}
        self.fitted = False

    def _get_ngrams(self, text: str) -> List[str]:
        """Extract character n-grams from text."""
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        ngrams = []
        for n in range(self.ngram_range[0], self.ngram_range[1] + 1):
            for i in range(len(text) - n + 1):
                ngrams.append(text[i : i + n])
        return ngrams

    def fit(self, documents: List[str]) -> None:
        """Fit the vectorizer on documents."""
        # Collect all n-grams
        doc_ngrams = []
        df = Counter()  # Document frequency

        for doc in documents:
            ngrams = self._get_ngrams(doc)
            doc_ngrams.append(Counter(ngrams))
            # Count unique n-grams per document
            for ngram in set(ngrams):
                df[ngram] += 1

        # Select top max_features by document frequency
        sorted_ngrams = sorted(df.items(), key=lambda x: x[1], reverse=True)
        self.vocabulary = {ngram: idx for idx, (ngram, _) in enumerate(sorted_ngrams[: self.max_features])}

        # Calculate IDF
        n_docs = len(documents)
        for ngram, idx in self.vocabulary.items():
            self.idf[idx] = math.log(n_docs / (df[ngram] + 1)) + 1

        self.fitted = True

    def transform(self, documents: List[str]) -> List[Dict[int, float]]:
        """Transform documents to TF-IDF vectors."""
        if not self.fitted:
            raise ValueError("Vectorizer not fitted")

        vectors = []
        for doc in documents:
            ngrams = self._get_ngrams(doc)
            tf = Counter(ngrams)
            total = sum(tf.values())
            if total == 0:
                vectors.append({})
                continue

            vector = {}
            for ngram, count in tf.items():
                if ngram in self.vocabulary:
                    idx = self.vocabulary[ngram]
                    tf_score = count / total
                    vector[idx] = tf_score * self.idf[idx]
            vectors.append(vector)

        return vectors

    def fit_transform(self, documents: List[str]) -> List[Dict[int, float]]:
        """Fit and transform in one step."""
        self.fit(documents)
        return self.transform(documents)


def cosine_similarity(vec1: Dict[int, float], vec2: Dict[int, float]) -> float:
    """Calculate cosine similarity between two sparse vectors."""
    if not vec1 or not vec2:
        return 0.0

    # Dot product
    dot = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in set(vec1) & set(vec2))

    # Magnitudes
    mag1 = math.sqrt(sum(v * v for v in vec1.values()))
    mag2 = math.sqrt(sum(v * v for v in vec2.values()))

    if mag1 == 0 or mag2 == 0:
        return 0.0

    return dot / (mag1 * mag2)


class RetrievalService:
    """Hybrid retrieval service: PostgreSQL FTS + TF-IDF."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._tfidf_cache: Dict[int, TFIDFVectorizer] = {}
        self._tfidf_documents: Dict[int, List[Tuple[int, str, str]]] = {}  # chatbot_id -> [(id, content, title)]

    async def search(
        self,
        chatbot_id: int,
        query: str,
        limit: int = None,
        category: str = None,
        retrieval_mode: str = "hybrid",
    ) -> List[RetrievalResult]:
        """
        Search for relevant content using hybrid retrieval.

        Args:
            chatbot_id: Chatbot to search in
            query: Search query
            limit: Maximum results
            category: Optional category filter
            retrieval_mode: fts, tfidf, hybrid, vector

        Returns:
            List of RetrievalResult ordered by relevance
        """
        limit = limit or settings.MAX_SEARCH_RESULTS
        chatbot = await self._get_chatbot(chatbot_id)

        # Use chatbot settings if not overridden
        if retrieval_mode == "hybrid":
            retrieval_mode = chatbot.retrieval_mode

        results = []

        if retrieval_mode in ("fts", "hybrid"):
            fts_results = await self._fts_search(chatbot_id, query, limit * 2, category)
            results.extend(fts_results)

        if retrieval_mode in ("tfidf", "hybrid"):
            tfidf_results = await self._tfidf_search(chatbot_id, query, limit * 2, category)
            results.extend(tfidf_results)

        if retrieval_mode == "vector":
            vector_results = await self._vector_search(chatbot_id, query, limit * 2, category)
            results.extend(vector_results)

        # Deduplicate and merge scores
        merged = self._merge_results(results, retrieval_mode)

        # Sort by score
        merged.sort(key=lambda x: x.score, reverse=True)

        # Apply threshold
        threshold = chatbot.similarity_threshold
        merged = [r for r in merged if r.score >= threshold]

        return merged[:limit]

    async def _get_chatbot(self, chatbot_id: int) -> Chatbot:
        """Get chatbot with settings."""
        result = await self.db.execute(
            select(Chatbot).where(Chatbot.id == chatbot_id)
        )
        chatbot = result.scalar_one_or_none()
        if not chatbot:
            raise ValueError(f"Chatbot {chatbot_id} not found")
        return chatbot

    async def _fts_search(
        self,
        chatbot_id: int,
        query: str,
        limit: int,
        category: str = None,
    ) -> List[RetrievalResult]:
        """PostgreSQL Full Text Search."""
        # Parse query for tsquery
        tsquery = self._parse_tsquery(query)

        # Search FAQs
        faq_sql = """
            SELECT id, question as content, question as title, 'faq' as source_type,
                   category, tags,
                   ts_rank_cd(to_tsvector(:lang, question || ' ' || answer), query) as score,
                   'faq'::text as source_table
            FROM faqs, plainto_tsquery(:lang, :query) query
            WHERE chatbot_id = :chatbot_id
              AND status = 'published'
              AND to_tsvector(:lang, question || ' ' || answer) @@ query
        """
        params = {"chatbot_id": chatbot_id, "query": query, "lang": settings.FTS_LANGUAGE}

        if category:
            faq_sql += " AND category = :category"
            params["category"] = category

        faq_sql += " ORDER BY score DESC LIMIT :limit"
        params["limit"] = limit

        result = await self.db.execute(text(faq_sql), params)
        faq_results = []
        for row in result.mappings():
            faq_results.append(
                RetrievalResult(
                    id=row["id"],
                    content=row["content"],
                    title=row["title"],
                    source_type="faq",
                    source_id=row["id"],
                    score=float(row["score"]),
                    metadata={"category": row["category"], "tags": row["tags"]},
                    category=row["category"],
                    tags=row["tags"],
                )
            )

        # Search Knowledge Chunks
        chunk_sql = """
            SELECT id, content, title, 'knowledge_chunk' as source_type,
                   NULL as category, NULL as tags,
                   ts_rank_cd(to_tsvector(:lang, content), query) as score,
                   'knowledge_chunk'::text as source_table
            FROM knowledge_chunks, plainto_tsquery(:lang, :query) query
            WHERE chatbot_id = :chatbot_id
              AND status = 'published'
              AND to_tsvector(:lang, content) @@ query
        """
        params = {"chatbot_id": chatbot_id, "query": query, "lang": settings.FTS_LANGUAGE}

        chunk_sql += " ORDER BY score DESC LIMIT :limit"
        params["limit"] = limit

        result = await self.db.execute(text(chunk_sql), params)
        chunk_results = []
        for row in result.mappings():
            chunk_results.append(
                RetrievalResult(
                    id=row["id"],
                    content=row["content"],
                    title=row["title"] or f"Chunk {row['id']}",
                    source_type="knowledge_chunk",
                    source_id=row["id"],
                    score=float(row["score"]),
                    metadata={},
                )
            )

        return faq_results + chunk_results

    def _parse_tsquery(self, query: str) -> str:
        """Parse query for PostgreSQL tsquery."""
        # Simple parsing: split by spaces, join with &
        terms = query.strip().split()
        if not terms:
            return ""
        return " & ".join(f"{term}:*" for term in terms)

    async def _tfidf_search(
        self,
        chatbot_id: int,
        query: str,
        limit: int,
        category: str = None,
    ) -> List[RetrievalResult]:
        """TF-IDF + character n-gram search."""
        # Get or build TF-IDF index for this chatbot
        vectorizer, documents = await self._get_tfidf_index(chatbot_id, category)

        if not documents:
            return []

        # Transform query
        query_vec = vectorizer.transform([query])[0]
        if not query_vec:
            return []

        # Calculate similarities
        results = []
        for doc_id, content, title in documents:
            doc_vec = vectorizer.transform([content])[0]
            score = cosine_similarity(query_vec, doc_vec)
            if score > 0:
                # Determine source type from ID mapping
                source_type = "faq" if doc_id > 1000000 else "knowledge_chunk"
                actual_id = doc_id % 1000000
                results.append(
                    RetrievalResult(
                        id=actual_id,
                        content=content,
                        title=title,
                        source_type=source_type,
                        source_id=actual_id,
                        score=score,
                        metadata={},
                    )
                )

        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]

    async def _get_tfidf_index(
        self, chatbot_id: int, category: str = None
    ) -> Tuple[TFIDFVectorizer, List[Tuple[int, str, str]]]:
        """Get or build TF-IDF index for chatbot."""
        cache_key = (chatbot_id, category or "all")

        if cache_key in self._tfidf_cache:
            return self._tfidf_cache[cache_key], self._tfidf_documents[cache_key]

        # Build documents list
        documents = []

        # FAQs
        faq_stmt = select(FAQ).where(
            FAQ.chatbot_id == chatbot_id,
            FAQ.status == ContentStatus.PUBLISHED,
        )
        if category:
            faq_stmt = faq_stmt.where(FAQ.category == category)

        faq_result = await self.db.execute(faq_stmt)
        for faq in faq_result.scalars():
            # Use ID offset to distinguish from chunks
            documents.append((faq.id + 1000000, faq.question + " " + faq.answer, faq.question))

        # Knowledge Chunks
        chunk_stmt = select(KnowledgeChunk).where(
            KnowledgeChunk.chatbot_id == chatbot_id,
            KnowledgeChunk.status == ContentStatus.PUBLISHED,
        )
        chunk_result = await self.db.execute(chunk_stmt)
        for chunk in chunk_result.scalars():
            documents.append((chunk.id, chunk.content, chunk.title or f"Chunk {chunk.id}"))

        if not documents:
            vectorizer = TFIDFVectorizer(
                ngram_range=settings.tfidf_ngram_range,
                max_features=settings.TFIDF_MAX_FEATURES,
            )
            self._tfidf_cache[cache_key] = vectorizer
            self._tfidf_documents[cache_key] = []
            return vectorizer, []

        # Build vectorizer
        vectorizer = TFIDFVectorizer(
            ngram_range=settings.tfidf_ngram_range,
            max_features=settings.TFIDF_MAX_FEATURES,
        )
        texts = [doc[1] for doc in documents]
        vectorizer.fit(texts)

        self._tfidf_cache[cache_key] = vectorizer
        self._tfidf_documents[cache_key] = documents

        return vectorizer, documents

    async def _vector_search(
        self,
        chatbot_id: int,
        query: str,
        limit: int,
        category: str = None,
    ) -> List[RetrievalResult]:
        """Vector similarity search using pgvector."""
        # This would use the embedding service - placeholder for now
        # Implementation would generate query embedding and search
        return []

    def _merge_results(
        self, results: List[RetrievalResult], mode: str
    ) -> List[RetrievalResult]:
        """Merge and deduplicate results from multiple sources."""
        merged: Dict[Tuple[str, int], RetrievalResult] = {}

        for result in results:
            key = (result.source_type, result.source_id)
            if key not in merged:
                merged[key] = result
            else:
                # Merge scores using weighted average
                existing = merged[key]
                if mode == "hybrid":
                    # Weight FTS higher than TF-IDF
                    weight = settings.RETRIEVAL_HYBRID_WEIGHT
                    existing.score = weight * existing.score + (1 - weight) * result.score
                else:
                    existing.score = max(existing.score, result.score)

        return list(merged.values())

    async def get_by_ids(
        self,
        chatbot_id: int,
        faq_ids: List[int] = None,
        chunk_ids: List[int] = None,
    ) -> List[RetrievalResult]:
        """Get specific FAQs/chunks by IDs for verification."""
        results = []

        if faq_ids:
            stmt = select(FAQ).where(
                FAQ.chatbot_id == chatbot_id,
                FAQ.id.in_(faq_ids),
                FAQ.status == ContentStatus.PUBLISHED,
            )
            result = await self.db.execute(stmt)
            for faq in result.scalars():
                results.append(
                    RetrievalResult(
                        id=faq.id,
                        content=faq.answer,
                        title=faq.question,
                        source_type="faq",
                        source_id=faq.id,
                        score=1.0,
                        metadata={"category": faq.category, "tags": faq.tags},
                        category=faq.category,
                        tags=faq.tags,
                    )
                )

        if chunk_ids:
            stmt = select(KnowledgeChunk).where(
                KnowledgeChunk.chatbot_id == chatbot_id,
                KnowledgeChunk.id.in_(chunk_ids),
                KnowledgeChunk.status == ContentStatus.PUBLISHED,
            )
            result = await self.db.execute(stmt)
            for chunk in result.scalars():
                results.append(
                    RetrievalResult(
                        id=chunk.id,
                        content=chunk.content,
                        title=chunk.title or f"Chunk {chunk.id}",
                        source_type="knowledge_chunk",
                        source_id=chunk.id,
                        score=1.0,
                        metadata={},
                    )
                )

        return results

    def invalidate_cache(self, chatbot_id: int) -> None:
        """Invalidate TF-IDF cache for a chatbot."""
        keys_to_remove = [k for k in self._tfidf_cache if k[0] == chatbot_id]
        for key in keys_to_remove:
            del self._tfidf_cache[key]
            del self._tfidf_documents[key]