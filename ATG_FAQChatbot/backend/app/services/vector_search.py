"""
Vector search service for semantic FAQ retrieval.

Uses pgvector for PostgreSQL-based vector similarity search.
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from sqlalchemy.orm import selectinload

from app.models.faq import FAQ
from app.services.embedding_service import EmbeddingService
from app.core.config import settings


class VectorSearchService:
    """Service for semantic vector search of FAQs."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.embedding_service = EmbeddingService()

    async def search(
        self,
        workspace_id: int,
        query: str,
        limit: int = None,
        threshold: float = None,
        category: str = None,
    ) -> List[FAQ]:
        """
        Search FAQs by semantic similarity.

        Args:
            workspace_id: Workspace to search in
            query: Search query
            limit: Maximum results (default from settings)
            threshold: Minimum similarity threshold (default from settings)
            category: Optional category filter

        Returns:
            List of FAQs ordered by relevance
        """
        if not self.embedding_service.is_configured:
            # Fallback to keyword search if embeddings not configured
            return await self._keyword_search(workspace_id, query, limit, category)

        limit = limit or settings.MAX_SEARCH_RESULTS
        threshold = threshold or settings.VECTOR_SIMILARITY_THRESHOLD

        # Generate query embedding
        query_embedding = await self.embedding_service.generate_embedding(query)
        if not query_embedding:
            return await self._keyword_search(workspace_id, query, limit, category)

        # Build SQL query with vector similarity
        sql = """
            SELECT id, question, answer, category, tags, priority, is_published,
                   workspace_id, created_at, updated_at,
                   1 - (embedding <=> :query_embedding) as similarity
            FROM faqs
            WHERE workspace_id = :workspace_id
              AND is_published = true
              AND embedding IS NOT NULL
        """
        params = {
            "workspace_id": workspace_id,
            "query_embedding": query_embedding,
        }

        if category:
            sql += " AND category = :category"
            params["category"] = category

        sql += """
            AND 1 - (embedding <=> :query_embedding) >= :threshold
            ORDER BY similarity DESC
            LIMIT :limit
        """
        params["threshold"] = threshold
        params["limit"] = limit

        result = await self.db.execute(text(sql), params)
        rows = result.mappings().all()

        # Convert to FAQ objects
        faqs = []
        for row in rows:
            faq = FAQ(
                id=row["id"],
                question=row["question"],
                answer=row["answer"],
                category=row["category"],
                tags=row["tags"],
                priority=row["priority"],
                is_published=row["is_published"],
                workspace_id=row["workspace_id"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )
            # Attach similarity score for reference
            faq._similarity = row["similarity"]
            faqs.append(faq)

        return faqs

    async def _keyword_search(
        self,
        workspace_id: int,
        query: str,
        limit: int = None,
        category: str = None,
    ) -> List[FAQ]:
        """
        Fallback keyword search using ILIKE.

        Args:
            workspace_id: Workspace to search in
            query: Search query
            limit: Maximum results
            category: Optional category filter

        Returns:
            List of FAQs
        """
        limit = limit or settings.MAX_SEARCH_RESULTS

        stmt = (
            select(FAQ)
            .where(
                FAQ.workspace_id == workspace_id,
                FAQ.is_published == True,
            )
        )

        if category:
            stmt = stmt.where(FAQ.category == category)

        # Simple keyword search on question and answer
        search_term = f"%{query}%"
        stmt = stmt.where(
            (FAQ.question.ilike(search_term)) | (FAQ.answer.ilike(search_term))
        )

        stmt = stmt.order_by(FAQ.priority.desc(), FAQ.created_at.desc()).limit(limit)

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_similar_faqs(
        self,
        faq_id: int,
        workspace_id: int,
        limit: int = 5,
    ) -> List[FAQ]:
        """
        Get FAQs similar to a given FAQ.

        Args:
            faq_id: Reference FAQ ID
            workspace_id: Workspace ID
            limit: Maximum results

        Returns:
            List of similar FAQs
        """
        # Get the reference FAQ
        result = await self.db.execute(
            select(FAQ).where(FAQ.id == faq_id, FAQ.workspace_id == workspace_id)
        )
        ref_faq = result.scalar_one_or_none()

        if not ref_faq or not ref_faq.embedding:
            return []

        # Search using the reference FAQ's embedding
        sql = """
            SELECT id, question, answer, category, tags, priority, is_published,
                   workspace_id, created_at, updated_at,
                   1 - (embedding <=> :ref_embedding) as similarity
            FROM faqs
            WHERE workspace_id = :workspace_id
              AND id != :faq_id
              AND is_published = true
              AND embedding IS NOT NULL
            ORDER BY similarity DESC
            LIMIT :limit
        """

        result = await self.db.execute(
            text(sql),
            {
                "workspace_id": workspace_id,
                "faq_id": faq_id,
                "ref_embedding": ref_faq.embedding,
                "limit": limit,
            },
        )

        rows = result.mappings().all()
        faqs = []
        for row in rows:
            faq = FAQ(
                id=row["id"],
                question=row["question"],
                answer=row["answer"],
                category=row["category"],
                tags=row["tags"],
                priority=row["priority"],
                is_published=row["is_published"],
                workspace_id=row["workspace_id"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )
            faq._similarity = row["similarity"]
            faqs.append(faq)

        return faqs