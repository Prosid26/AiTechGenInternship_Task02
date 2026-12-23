"""Feedback model for user feedback on chat responses."""
from datetime import datetime, timezone
from typing import  Optional, TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, ForeignKey, Index, Enum as SQLEnum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import FeedbackType

if TYPE_CHECKING:
    from app.models.chatbot import Chatbot
    from app.models.chat import ChatMessage
    from app.models.user import User


class Feedback(Base):
    """User feedback on chat responses."""

    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    feedback_type: Mapped[FeedbackType] = mapped_column(
        SQLEnum(FeedbackType), nullable=False
    )
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    message_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chat_messages.id", ondelete="SET NULL"), nullable=True, index=True
    )
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    session_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Context
    question: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    citations: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Metadata
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ip_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    feedback_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="feedback")
    message: Mapped[Optional["ChatMessage"]] = relationship("ChatMessage")
    user: Mapped[Optional["User"]] = relationship("User")

    # Indexes
    __table_args__ = (
        Index("ix_feedback_chatbot_type", "chatbot_id", "feedback_type"),
        Index("ix_feedback_chatbot_created", "chatbot_id", "created_at"),
        Index("ix_feedback_session", "session_id"),
    )

    def __repr__(self) -> str:
        return f"<Feedback(id={self.id}, type={self.feedback_type}, chatbot_id={self.chatbot_id})>"