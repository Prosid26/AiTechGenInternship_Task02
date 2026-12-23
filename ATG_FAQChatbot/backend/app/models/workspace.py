from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, String, Boolean, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.faq import FAQ
    from app.models.chat import ChatSession
    from app.models.widget_key import WidgetKey


class Workspace(Base):
    """Workspace model for multi-tenant FAQ management."""

    __tablename__ = "workspaces"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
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

    # Widget customization
    widget_primary_color: Mapped[str] = mapped_column(
        String(7), default="#3B82F6", nullable=False
    )
    widget_position: Mapped[str] = mapped_column(
        String(20), default="bottom-right", nullable=False
    )
    widget_theme: Mapped[str] = mapped_column(
        String(10), default="auto", nullable=False
    )
    widget_title: Mapped[str] = mapped_column(
        String(100), default="Chat with us", nullable=False
    )
    widget_welcome_message: Mapped[str] = mapped_column(
        String(500), default="How can I help you today?", nullable=False
    )

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="workspaces")
    faqs: Mapped[list["FAQ"]] = relationship(
        "FAQ", back_populates="workspace", cascade="all, delete-orphan"
    )
    chat_sessions: Mapped[list["ChatSession"]] = relationship(
        "ChatSession", back_populates="workspace", cascade="all, delete-orphan"
    )
    widget_keys: Mapped[list["WidgetKey"]] = relationship(
        "WidgetKey", back_populates="workspace", cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("ix_workspaces_owner_slug", "owner_id", "slug", unique=True),
    )

    def __repr__(self) -> str:
        return f"<Workspace(id={self.id}, name='{self.name}', slug='{self.slug}')>"