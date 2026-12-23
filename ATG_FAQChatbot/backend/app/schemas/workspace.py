from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class WorkspaceBase(BaseModel):
    """Base workspace schema."""

    name: str = Field(..., min_length=1, max_length=255, description="Workspace name")
    slug: str = Field(
        ..., min_length=1, max_length=100, pattern=r"^[a-z0-9-]+$", description="Workspace slug (lowercase, alphanumeric, hyphens)"
    )
    description: Optional[str] = Field(None, description="Workspace description")


class WorkspaceCreate(WorkspaceBase):
    """Schema for creating a workspace."""

    pass


class WorkspaceUpdate(BaseModel):
    """Schema for updating a workspace."""

    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Workspace name")
    description: Optional[str] = Field(None, description="Workspace description")
    is_active: Optional[bool] = Field(None, description="Workspace active status")
    widget_primary_color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$", description="Widget primary color")
    widget_position: Optional[str] = Field(None, pattern=r"^(bottom-right|bottom-left)$", description="Widget position")
    widget_theme: Optional[str] = Field(None, pattern=r"^(light|dark|auto)$", description="Widget theme")
    widget_title: Optional[str] = Field(None, max_length=100, description="Widget title")
    widget_welcome_message: Optional[str] = Field(None, max_length=500, description="Widget welcome message")


class WorkspaceResponse(WorkspaceBase):
    """Schema for workspace response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime
    widget_primary_color: str
    widget_position: str
    widget_theme: str
    widget_title: str
    widget_welcome_message: str


class WorkspaceDetailResponse(WorkspaceResponse):
    """Schema for workspace detail response with related counts."""

    faq_count: int = 0
    chat_session_count: int = 0
    widget_key_count: int = 0