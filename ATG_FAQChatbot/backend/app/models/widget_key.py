"""Widget API key for public chatbot embedding."""
from datetime import datetime, timezone
from typing import  Optional, List, TYPE_CHECKING

from sqlalchemy import DateTime, String, Boolean, ForeignKey, Index, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.chatbot import Chatbot
    from app.models.chat import ChatSession


class WidgetKey(Base):
    """Widget API key for public chatbot embedding."""

    __tablename__ = "widget_keys"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    public_key: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    secret_key: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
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
    last_used_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Rate limiting
    rate_limit_per_minute: Mapped[int] = mapped_column(default=60, nullable=False)
    rate_limit_per_day: Mapped[int] = mapped_column(default=10000, nullable=False)

    # Allowed origins (comma-separated, * for all)
    allowed_origins: Mapped[List[str]] = mapped_column(JSON, default=["*"], nullable=False)

    # Widget overrides
    widget_title: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    widget_welcome_message: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    widget_primary_color: Mapped[Optional[str]] = mapped_column(String(7), nullable=True)
    widget_position: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    widget_theme: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    # Relationships
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="widget_keys")
    chat_sessions: Mapped[List["ChatSession"]] = relationship(
        "ChatSession", back_populates="widget_key"
    )

    # Indexes
    __table_args__ = (
        Index("ix_widget_keys_chatbot_active", "chatbot_id", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<WidgetKey(id={self.id}, public_key='{self.public_key[:20]}...', chatbot_id={self.chatbot_id})>"