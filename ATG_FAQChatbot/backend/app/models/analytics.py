"""Analytics event model for tracking usage."""
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, ForeignKey, Index, Enum as SQLEnum, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AnalyticsEventType

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.chatbot import Chatbot
    from app.models.user import User


class AnalyticsEvent(Base):
    """Analytics event for tracking usage and performance."""

    __tablename__ = "analytics_events"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    event_type: Mapped[AnalyticsEventType] = mapped_column(
        SQLEnum(AnalyticsEventType), nullable=False, index=True
    )
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chatbot_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=True, index=True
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

    # Event data
    event_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Metrics
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cost_usd: Mapped[Optional[float]] = mapped_column(nullable=True)

    # Context
    ip_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    referrer: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="analytics_events")
    chatbot: Mapped[Optional["Chatbot"]] = relationship("Chatbot")
    user: Mapped[Optional["User"]] = relationship("User")

    # Indexes
    __table_args__ = (
        Index("ix_analytics_org_type_date", "organization_id", "event_type", "created_at"),
        Index("ix_analytics_chatbot_type_date", "chatbot_id", "event_type", "created_at"),
        Index("ix_analytics_session", "session_id"),
        Index("ix_analytics_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<AnalyticsEvent(id={self.id}, type={self.event_type}, org_id={self.organization_id})>"