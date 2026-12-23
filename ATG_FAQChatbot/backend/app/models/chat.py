"""Chat models for conversations."""
from datetime import datetime, timezone
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, ForeignKey, Enum as SQLEnum, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.chatbot import Chatbot
    from app.models.widget_key import WidgetKey
    from app.models.faq import FAQ
    from app.models.handoff import HandoffTicket


class MessageRole(str, enum.Enum):
    """Chat message roles."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatSession(Base):
    """Chat session model."""

    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    chatbot_id: Mapped[int] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    widget_key_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("widget_keys.id", ondelete="SET NULL"), nullable=True, index=True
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

    # Session metadata
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    session_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="chat_sessions")
    chatbot: Mapped["Chatbot"] = relationship("Chatbot", back_populates="chat_sessions")
    widget_key: Mapped[Optional["WidgetKey"]] = relationship("WidgetKey", back_populates="chat_sessions")
    messages: Mapped[List["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at"
    )
    handoff_tickets: Mapped[List["HandoffTicket"]] = relationship(
        "HandoffTicket", back_populates="session"
    )

    def __repr__(self) -> str:
        return f"<ChatSession(id={self.id}, chatbot_id={self.chatbot_id})>"


class ChatMessage(Base):
    """Chat message model."""

    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[MessageRole] = mapped_column(
        SQLEnum(MessageRole), nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # For assistant messages
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(nullable=True)
    latency_ms: Mapped[Optional[int]] = mapped_column(nullable=True)

    # Retrieval metadata
    retrieval_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    retrieval_results: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    verification_passed: Mapped[Optional[bool]] = mapped_column(nullable=True)
    contradiction_detected: Mapped[Optional[bool]] = mapped_column(nullable=True)

    # Relationships
    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")
    citations: Mapped[List["Citation"]] = relationship(
        "Citation", back_populates="message", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<ChatMessage(id={self.id}, role={self.role}, session_id={self.session_id})>"


class Citation(Base):
    """Citation model linking messages to FAQ/KnowledgeChunk sources."""

    __tablename__ = "citations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    message_id: Mapped[int] = mapped_column(
        ForeignKey("chat_messages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    faq_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("faqs.id", ondelete="CASCADE"), nullable=True, index=True
    )
    knowledge_chunk_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("knowledge_chunks.id", ondelete="CASCADE"), nullable=True, index=True
    )
    relevance_score: Mapped[float] = mapped_column(nullable=False)
    snippet: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(String(50), nullable=False)  # faq, knowledge_chunk
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    message: Mapped["ChatMessage"] = relationship("ChatMessage", back_populates="citations")
    faq: Mapped[Optional["FAQ"]] = relationship("FAQ", back_populates="citations")
    knowledge_chunk: Mapped[Optional["KnowledgeChunk"]] = relationship("KnowledgeChunk")

    # Indexes
    __table_args__ = (
        Index("ix_citations_message_source", "message_id", "source_type"),
    )

    def __repr__(self) -> str:
        return f"<Citation(id={self.id}, message_id={self.message_id}, source_type={self.source_type})>"