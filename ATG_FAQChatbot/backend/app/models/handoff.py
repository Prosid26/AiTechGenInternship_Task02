"""Handoff ticket model for support escalation."""
from datetime import datetime, timezone
from typing import  Optional, TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, ForeignKey, Index, Enum as SQLEnum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import HandoffStatus, HandoffPriority

if TYPE_CHECKING:
    from app.models.chatbot import Chatbot
    from app.models.user import User
    from app.models.chat import ChatSession


class HandoffTicket(Base):
    """Support handoff ticket for human escalation."""

    __tablename__ = "handoff_tickets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[HandoffStatus] = mapped_column(
        SQLEnum(HandoffStatus), default=HandoffStatus.OPEN, nullable=False
    )
    priority: Mapped[HandoffPriority] = mapped_column(
        SQLEnum(HandoffPriority), default=HandoffPriority.MEDIUM, nullable=False
    )
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    session_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chat_sessions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_by: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    assigned_to: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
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
    resolved_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    closed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Context
    user_question: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    bot_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    conversation_history: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    # Contact info (for widget users)
    contact_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    contact_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Resolution
    resolution: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resolution_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Metadata
    tags: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    ticket_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="handoff_tickets")
    session: Mapped[Optional["ChatSession"]] = relationship("ChatSession")
    creator: Mapped[Optional["User"]] = relationship("User", foreign_keys=[created_by])
    assignee: Mapped[Optional["User"]] = relationship("User", foreign_keys=[assigned_to])

    # Indexes
    __table_args__ = (
        Index("ix_handoff_chatbot_status", "chatbot_id", "status"),
        Index("ix_handoff_chatbot_priority", "chatbot_id", "priority"),
        Index("ix_handoff_assignee", "assigned_to"),
        Index("ix_handoff_created", "chatbot_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<HandoffTicket(id={self.id}, title='{self.title}', status={self.status}, priority={self.priority})>"