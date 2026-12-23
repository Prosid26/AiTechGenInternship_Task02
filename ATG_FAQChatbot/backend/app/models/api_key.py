"""API Key model for programmatic access."""
from datetime import datetime, timezone
from typing import  Optional, List, TYPE_CHECKING

from sqlalchemy import DateTime, String, Boolean, ForeignKey, Index, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import APIKeyScope

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.chatbot import Chatbot
    from app.models.user import User


class APIKey(Base):
    """API Key for programmatic access with scoped permissions."""

    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    key_prefix: Mapped[str] = mapped_column(String(20), nullable=False)  # First 8 chars for identification
    scopes: Mapped[List[APIKeyScope]] = mapped_column(JSON, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chatbot_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chatbots.id", ondelete="CASCADE"), nullable=True, index=True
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
    last_used_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    revoked_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Rate limiting
    rate_limit_per_minute: Mapped[int] = mapped_column(default=60, nullable=False)
    rate_limit_per_day: Mapped[int] = mapped_column(default=10000, nullable=False)

    # Allowed IPs (optional)
    allowed_ips: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="api_keys")
    chatbot: Mapped[Optional["Chatbot"]] = relationship("Chatbot", back_populates="api_keys")
    creator: Mapped["User"] = relationship("User", back_populates="api_keys")

    # Indexes
    __table_args__ = (
        Index("ix_api_keys_org_active", "organization_id", "is_active"),
        Index("ix_api_keys_chatbot_active", "chatbot_id", "is_active"),
        Index("ix_api_keys_expires", "expires_at"),
    )

    def __repr__(self) -> str:
        return f"<APIKey(id={self.id}, name='{self.name}', prefix='{self.key_prefix}', org_id={self.organization_id})>"