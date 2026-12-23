"""Organization model for multi-tenant architecture."""
from datetime import datetime, timezone
from typing import Optional, List, TYPE_CHECKING, List

from sqlalchemy import DateTime, String, Boolean, Text, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.chatbot import Chatbot
    from app.models.api_key import APIKey
    from app.models.webhook import Webhook
    from app.models.analytics import AnalyticsEvent


class Organization(Base):
    """Organization model for multi-tenant isolation."""

    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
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

    # Settings
    default_language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)

    # Limits
    max_chatbots: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    max_members: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    max_monthly_messages: Mapped[int] = mapped_column(Integer, default=100000, nullable=False)

    # Features
    enable_analytics: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    enable_webhooks: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    enable_custom_llm: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="owned_organizations")
    chatbots: Mapped[List["Chatbot"]] = relationship(
        "Chatbot", back_populates="organization", cascade="all, delete-orphan"
    )
    api_keys: Mapped[List["APIKey"]] = relationship(
        "APIKey", back_populates="organization", cascade="all, delete-orphan"
    )
    webhooks: Mapped[List["Webhook"]] = relationship(
        "Webhook", back_populates="organization", cascade="all, delete-orphan"
    )
    analytics_events: Mapped[List["AnalyticsEvent"]] = relationship(
        "AnalyticsEvent", back_populates="organization", cascade="all, delete-orphan"
    )
    members: Mapped[List["OrganizationMember"]] = relationship(
        "OrganizationMember", back_populates="organization", cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("ix_organizations_owner_slug", "owner_id", "slug", unique=True),
    )

    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name='{self.name}', slug='{self.slug}')>"