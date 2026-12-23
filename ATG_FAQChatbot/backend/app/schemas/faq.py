from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict


class FAQBase(BaseModel):
    """Base FAQ schema."""

    question: str = Field(..., min_length=1, description="FAQ question")
    answer: str = Field(..., min_length=1, description="FAQ answer")
    category: Optional[str] = Field(None, max_length=100, description="FAQ category")
    tags: Optional[List[str]] = Field(default_factory=list, description="FAQ tags")
    priority: int = Field(default=0, description="FAQ priority (higher = more important)")
    is_published: bool = Field(default=True, description="Whether FAQ is published")


class FAQCreate(FAQBase):
    """Schema for creating an FAQ."""

    pass


class FAQUpdate(BaseModel):
    """Schema for updating an FAQ."""

    question: Optional[str] = Field(None, min_length=1, description="FAQ question")
    answer: Optional[str] = Field(None, min_length=1, description="FAQ answer")
    category: Optional[str] = Field(None, max_length=100, description="FAQ category")
    tags: Optional[List[str]] = Field(None, description="FAQ tags")
    priority: Optional[int] = Field(None, description="FAQ priority")
    is_published: Optional[bool] = Field(None, description="Whether FAQ is published")


class FAQResponse(FAQBase):
    """Schema for FAQ response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    workspace_id: int
    created_at: datetime
    updated_at: datetime


class FAQBulkCreate(BaseModel):
    """Schema for bulk creating FAQs."""

    faqs: List[FAQCreate] = Field(..., min_length=1, max_length=100)