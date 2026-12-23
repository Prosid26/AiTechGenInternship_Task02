"""Knowledge chunk model for document-level retrieval."""
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, ForeignKey, Index, Integer, Enum as SQLEnum, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector

from app.core.database import Base
from app.models.enums import ContentStatus

if TYPE_CHECKING:
    from app.models.chatbot import Chatbot
    from app.models.faq import FAQ
    from app.models.ingestion_job import IngestionJob


class KnowledgeChunk(Base):
    """Knowledge chunk model for document-level retrieval with TF-IDF."""

    __tablename__ = "knowledge_chunks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    chunk_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_chunks: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[ContentStatus] = mapped_column(
        SQLEnum(ContentStatus), default=ContentStatus.PENDING_REVIEW, nullable=False
    )
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    faq_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("faqs.id", ondelete="CASCADE"), nullable=True, index=True
    )
    ingestion_job_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("ingestion_jobs.id", ondelete="SET NULL"), nullable=True, index=True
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

    # Vector embedding for semantic search
    embedding: Mapped[Optional[list[float]]] = mapped_column(
        Vector(1536), nullable=True
    )

    # TF-IDF vector (stored as sparse vector JSON)
    tfidf_vector: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Source tracking
    source_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    source_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Content freshness
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Prompt injection flag
    prompt_injection_flag: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    prompt_injection_score: Mapped[Optional[float]] = mapped_column(nullable=True)

    # Relationships
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="knowledge_chunks")
    faq: Mapped[Optional["FAQ"]] = relationship("FAQ", back_populates="knowledge_chunks")
    ingestion_job: Mapped[Optional["IngestionJob"]] = relationship("IngestionJob", back_populates="chunks")

    # Indexes
    __table_args__ = (
        Index("ix_knowledge_chunks_chatbot_status", "chatbot_id", "status"),
        Index("ix_knowledge_chunks_chatbot_faq", "chatbot_id", "faq_id"),
        Index("ix_knowledge_chunks_job", "ingestion_job_id"),
        Index("ix_knowledge_chunks_expires", "chatbot_id", "expires_at"),
        Index("ix_knowledge_chunks_injection", "chatbot_id", "prompt_injection_flag"),
    )

    def __repr__(self) -> str:
        return f"<KnowledgeChunk(id={self.id}, chatbot_id={self.chatbot_id}, status={self.status})>"