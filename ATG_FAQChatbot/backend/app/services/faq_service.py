"""FAQ service for managing FAQs."""
from typing import  List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.models.faq import FAQ
from app.models.chatbot import Chatbot
from app.models.enums import ContentStatus
from app.services.embedding_service import EmbeddingService


class FAQService:
    """Service for FAQ operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.embedding_service = EmbeddingService()

    async def create_faq(
        self,
        chatbot_id: int,
        question: str,
        answer: str,
        category: str = None,
        tags: str = None,
        priority: int = 0,
        user_id: int = None,
    ) -> FAQ:
        """Create a new FAQ."""
        faq = FAQ(
            question=question,
            answer=answer,
            category=category,
            tags=tags,
            priority=priority,
            status=ContentStatus.PENDING_REVIEW,
            chatbot_id=chatbot_id,
            created_by=user_id,
            source_type="manual",
        )
        self.db.add(faq)
        await self.db.flush()

        # Generate embedding if configured
        if self.embedding_service.is_configured:
            embedding = await self.embedding_service.generate_embedding(
                f"Q: {question}\nA: {answer}"
            )
            if embedding:
                faq.embedding = embedding

        await self.db.commit()
        await self.db.refresh(faq)
        return faq

    async def get_faq(self, faq_id: int, chatbot_id: int) -> Optional[FAQ]:
        """Get FAQ by ID."""
        result = await self.db.execute(
            select(FAQ).where(FAQ.id == faq_id, FAQ.chatbot_id == chatbot_id)
        )
        return result.scalar_one_or_none()

    async def list_faqs(
        self,
        chatbot_id: int,
        status: ContentStatus = None,
        category: str = None,
        search: str = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[FAQ]:
        """List FAQs with filters."""
        stmt = select(FAQ).where(FAQ.chatbot_id == chatbot_id)

        if status:
            stmt = stmt.where(FAQ.status == status)
        if category:
            stmt = stmt.where(FAQ.category == category)
        if search:
            search_term = f"%{search}%"
            stmt = stmt.where(
                or_(
                    FAQ.question.ilike(search_term),
                    FAQ.answer.ilike(search_term),
                )
            )

        stmt = stmt.order_by(FAQ.priority.desc(), FAQ.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update_faq(
        self,
        faq_id: int,
        chatbot_id: int,
        question: str = None,
        answer: str = None,
        category: str = None,
        tags: str = None,
        priority: int = None,
        status: ContentStatus = None,
        user_id: int = None,
    ) -> Optional[FAQ]:
        """Update an FAQ."""
        faq = await self.get_faq(faq_id, chatbot_id)
        if not faq:
            return None

        if question is not None:
            faq.question = question
        if answer is not None:
            faq.answer = answer
        if category is not None:
            faq.category = category
        if tags is not None:
            faq.tags = tags
        if priority is not None:
            faq.priority = priority
        if status is not None:
            faq.status = status
            if status == ContentStatus.PUBLISHED and not faq.published_at:
                from datetime import datetime, timezone
                faq.published_at = datetime.now(timezone.utc)
            if status == ContentStatus.PUBLISHED and user_id:
                faq.approved_by = user_id
                from datetime import datetime, timezone
                faq.approved_at = datetime.now(timezone.utc)

        faq.version += 1

        # Regenerate embedding if content changed
        if (question is not None or answer is not None) and self.embedding_service.is_configured:
            embedding = await self.embedding_service.generate_embedding(
                f"Q: {faq.question}\nA: {faq.answer}"
            )
            if embedding:
                faq.embedding = embedding

        await self.db.commit()
        await self.db.refresh(faq)
        return faq

    async def delete_faq(self, faq_id: int, chatbot_id: int) -> bool:
        """Delete an FAQ."""
        faq = await self.get_faq(faq_id, chatbot_id)
        if not faq:
            return False

        await self.db.delete(faq)
        await self.db.commit()
        return True

    async def publish_faq(self, faq_id: int, chatbot_id: int, user_id: int) -> Optional[FAQ]:
        """Publish an FAQ (approve from pending_review)."""
        return await self.update_faq(
            faq_id, chatbot_id, status=ContentStatus.PUBLISHED, user_id=user_id
        )

    async def archive_faq(self, faq_id: int, chatbot_id: int) -> Optional[FAQ]:
        """Archive an FAQ."""
        return await self.update_faq(faq_id, chatbot_id, status=ContentStatus.ARCHIVED)

    async def reject_faq(self, faq_id: int, chatbot_id: int) -> Optional[FAQ]:
        """Reject an FAQ."""
        return await self.update_faq(faq_id, chatbot_id, status=ContentStatus.REJECTED)

    async def get_categories(self, chatbot_id: int) -> List[str]:
        """Get all categories for a chatbot."""
        result = await self.db.execute(
            select(FAQ.category)
            .where(FAQ.chatbot_id == chatbot_id, FAQ.category.is_not(None))
            .distinct()
        )
        return [r[0] for r in result.all()]

    async def count_faqs(
        self,
        chatbot_id: int,
        status: ContentStatus = None,
    ) -> int:
        """Count FAQs."""
        stmt = select(func.count(FAQ.id)).where(FAQ.chatbot_id == chatbot_id)
        if status:
            stmt = stmt.where(FAQ.status == status)
        result = await self.db.execute(stmt)
        return result.scalar() or 0