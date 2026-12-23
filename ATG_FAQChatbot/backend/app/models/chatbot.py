"""Chatbot model for multi-tenant FAQ chatbots."""
from datetime import datetime, timezone
from typing import Optional, List, TYPE_CHECKING, List

from sqlalchemy import DateTime, String, Boolean, Text, ForeignKey, Index, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.faq import FAQ
    from app.models.knowledge_chunk import KnowledgeChunk
    from app.models.ingestion_job import IngestionJob
    from app.models.feedback import Feedback
    from app.models.handoff import HandoffTicket
    from app.models.widget_key import WidgetKey
    from app.models.chat import ChatSession
    from app.models.api_key import APIKey


class Chatbot(Base):
    """Chatbot model - a tenant-isolated FAQ chatbot within an organization."""

    __tablename__ = "chatbots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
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

    # Domain allowlisting for widget embedding
    allowed_domains: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Chatbot configuration
    system_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    default_language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    response_length: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)  # short, medium, long

    # Retrieval settings
    retrieval_mode: Mapped[str] = mapped_column(String(20), default="hybrid", nullable=False)  # fts, tfidf, hybrid, vector
    similarity_threshold: Mapped[float] = mapped_column(default=0.7, nullable=False)
    max_results: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    enable_contradiction_detection: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    enforce_freshness: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    content_ttl_days: Mapped[int] = mapped_column(Integer, default=365, nullable=False)

    # Widget customization
    widget_primary_color: Mapped[str] = mapped_column(String(7), default="#3B82F6", nullable=False)
    widget_position: Mapped[str] = mapped_column(String(20), default="bottom-right", nullable=False)
    widget_theme: Mapped[str] = mapped_column(String(10), default="auto", nullable=False)
    widget_title: Mapped[str] = mapped_column(String(100), default="Chat with us", nullable=False)
    widget_welcome_message: Mapped[str] = mapped_column(String(500), default="How can I help you today?", nullable=False)
    widget_show_powered_by: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Rate limiting
    rate_limit_per_minute: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    rate_limit_per_day: Mapped[int] = mapped_column(Integer, default=10000, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="chatbots")
    faqs: Mapped[List["FAQ"]] = relationship(
        "FAQ", back_populates="chatbot", cascade="all, delete-orphan"
    )
    knowledge_chunks: Mapped[List["KnowledgeChunk"]] = relationship(
        "KnowledgeChunk", back_populates="chatbot", cascade="all, delete-orphan"
    )
    ingestion_jobs: Mapped[List["IngestionJob"]] = relationship(
        "IngestionJob", back_populates="chatbot", cascade="all, delete-orphan"
    )
    feedback: Mapped[List["Feedback"]] = relationship(
        "Feedback", back_populates="chatbot", cascade="all, delete-orphan"
    )
    handoff_tickets: Mapped[List["HandoffTicket"]] = relationship(
        "HandoffTicket", back_populates="chatbot", cascade="all, delete-orphan"
    )
    widget_keys: Mapped[List["WidgetKey"]] = relationship(
        "WidgetKey", back_populates="chatbot", cascade="all, delete-orphan"
    )
    chat_sessions: Mapped[List["ChatSession"]] = relationship(
        "ChatSession", back_populates="chatbot", cascade="all, delete-orphan"
    )
    api_keys: Mapped[List["APIKey"]] = relationship(
        "APIKey", back_populates="chatbot", cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("ix_chatbots_org_slug", "organization_id", "slug", unique=True),
        Index("ix_chatbots_org_active", "organization_id", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<Chatbot(id={self.id}, name='{self.name}', slug='{self.slug}', org_id={self.organization_id})>"