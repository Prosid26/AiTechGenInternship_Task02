from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict

from app.models.chat import MessageRole


class ChatMessageBase(BaseModel):
    """Base chat message schema."""

    role: MessageRole = Field(..., description="Message role")
    content: str = Field(..., min_length=1, description="Message content")


class ChatMessageCreate(ChatMessageBase):
    """Schema for creating a chat message."""

    pass


class ChatMessageResponse(ChatMessageBase):
    """Schema for chat message response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    created_at: datetime
    citations: List["CitationResponse"] = []


class ChatSessionBase(BaseModel):
    """Base chat session schema."""

    title: Optional[str] = Field(None, max_length=255, description="Session title")


class ChatSessionCreate(ChatSessionBase):
    """Schema for creating a chat session."""

    pass


class ChatSessionResponse(ChatSessionBase):
    """Schema for chat session response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[int]
    workspace_id: int
    widget_key_id: Optional[int]
    created_at: datetime
    updated_at: datetime
    message_count: int = 0


class CitationResponse(BaseModel):
    """Schema for citation response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    faq_id: int
    faq_question: str
    faq_answer: str
    relevance_score: float
    snippet: str


class ChatRequest(BaseModel):
    """Schema for chat request."""

    message: str = Field(..., min_length=1, max_length=4000, description="User message")
    session_id: Optional[int] = Field(None, description="Existing session ID (optional)")


class ChatResponse(BaseModel):
    """Schema for chat response."""

    session_id: int
    message: ChatMessageResponse
    citations: List[CitationResponse] = []