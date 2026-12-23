"""Ingestion job model for tracking data ingestion."""
from datetime import datetime, timezone
from typing import Optional, List, TYPE_CHECKING, List

from sqlalchemy import DateTime, String, Text, ForeignKey, Index, Integer, Enum as SQLEnum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import IngestionStatus, IngestionSourceType

if TYPE_CHECKING:
    from app.models.chatbot import Chatbot
    from app.models.user import User
    from app.models.knowledge_chunk import KnowledgeChunk


class IngestionJob(Base):
    """Ingestion job for tracking data ingestion operations."""

    __tablename__ = "ingestion_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[IngestionSourceType] = mapped_column(
        SQLEnum(IngestionSourceType), nullable=False
    )
    status: Mapped[IngestionStatus] = mapped_column(
        SQLEnum(IngestionStatus), default=IngestionStatus.PENDING, nullable=False
    )
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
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
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Source configuration
    source_config: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Progress tracking
    total_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    successful_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Error tracking
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Results
    result_summary: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="ingestion_jobs")
    creator: Mapped["User"] = relationship("User")
    chunks: Mapped[List["KnowledgeChunk"]] = relationship(
        "KnowledgeChunk", back_populates="ingestion_job"
    )

    # Indexes
    __table_args__ = (
        Index("ix_ingestion_jobs_chatbot_status", "chatbot_id", "status"),
        Index("ix_ingestion_jobs_chatbot_created", "chatbot_id", "created_at"),
        Index("ix_ingestion_jobs_creator", "created_by"),
    )

    def __repr__(self) -> str:
        return f"<IngestionJob(id={self.id}, name='{self.name}', status={self.status}, chatbot_id={self.chatbot_id})>"