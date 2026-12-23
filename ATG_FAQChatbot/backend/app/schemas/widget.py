from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict


class WidgetKeyBase(BaseModel):
    """Base widget key schema."""

    name: str = Field(..., min_length=1, max_length=255, description="Key name")
    rate_limit_per_minute: int = Field(default=60, ge=1, le=1000, description="Rate limit per minute")
    rate_limit_per_day: int = Field(default=10000, ge=1, le=1000000, description="Rate limit per day")
    allowed_origins: str = Field(default="*", description="Comma-separated allowed origins (* for all)")


class WidgetKeyCreate(WidgetKeyBase):
    """Schema for creating a widget key."""

    pass


class WidgetKeyResponse(WidgetKeyBase):
    """Schema for widget key response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    public_key: str
    secret_key: str
    is_active: bool
    workspace_id: int
    created_at: datetime
    updated_at: datetime
    last_used_at: Optional[datetime]


class WidgetChatRequest(BaseModel):
    """Schema for widget chat request."""

    message: str = Field(..., min_length=1, max_length=4000, description="User message")
    session_id: Optional[str] = Field(None, description="Client-side session ID")
    widget_key: str = Field(..., description="Widget public key")


class WidgetChatResponse(BaseModel):
    """Schema for widget chat response."""

    session_id: str
    message: str
    citations: List[dict] = []


class WidgetConfigResponse(BaseModel):
    """Schema for widget configuration response."""

    workspace_name: str
    widget_primary_color: str
    widget_position: str
    widget_theme: str
    widget_title: str
    widget_welcome_message: str