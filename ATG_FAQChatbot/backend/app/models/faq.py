"""FAQ model with vector embeddings for semantic search."""
from datetime import datetime, timezone
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, ForeignKey, Index, Integer, Enum as SQLEnum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector

from app.core.database import Base
from app.models.enums import ContentStatus

if TYPE_CHECKING:
    from app.models.chatbot import Chatbot
    from app.models.knowledge_chunk import KnowledgeChunk
    from app.models.citation import Citation


class FAQ(Base):
    """FAQ model with vector embeddings for semantic search."""

    __tablename__ = "faqs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON array as string
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[ContentStatus] = mapped_column(
        SQLEnum(ContentStatus), default=ContentStatus.PENDING_REVIEW, nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    approved_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Vector embedding for semantic search
    embedding: Mapped[Optional[list[float]]] = mapped_column(
        Vector(1536), nullable=True
    )

    # Source tracking
    source_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # manual, csv, file_upload, web_crawl
    source_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Content freshness
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="faqs")
    knowledge_chunks: Mapped[List["KnowledgeChunk"]] = relationship(
        "KnowledgeChunk", back_populates="faq", cascade="all, delete-orphan"
    )
    citations: Mapped[List["Citation"]] = relationship(
        "Citation", back_populates="faq", cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("ix_faqs_chatbot_status", "chatbot_id", "status"),
        Index("ix_faqs_chatbot_category", "chatbot_id", "category"),
        Index("ix_faqs_chatbot_published", "chatbot_id", "status", "published_at"),
        Index("ix_faqs_chatbot_expires", "chatbot_id", "expires_at"),
    )

    def __repr__(self) -> str:
        return f"<FAQ(id={self.id}, question='{self.question[:50]}...', status={self.status})>"