"""Schemas package exports."""
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserInDB
from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceResponse,
    WorkspaceDetailResponse,
)
from app.schemas.faq import FAQCreate, FAQUpdate, FAQResponse, FAQBulkCreate
from app.schemas.chat import (
    ChatMessageCreate,
    ChatMessageResponse,
    ChatSessionCreate,
    ChatSessionResponse,
    ChatRequest,
    ChatResponse,
    CitationResponse,
)
from app.schemas.widget import WidgetKeyCreate, WidgetKeyResponse, WidgetChatRequest, WidgetChatResponse
from app.schemas.auth import Token, TokenData, LoginRequest, RegisterRequest

__all__ = [
    # User
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInDB",
    # Workspace
    "WorkspaceCreate",
    "WorkspaceUpdate",
    "WorkspaceResponse",
    "WorkspaceDetailResponse",
    # FAQ
    "FAQCreate",
    "FAQUpdate",
    "FAQResponse",
    "FAQBulkCreate",
    # Chat
    "ChatMessageCreate",
    "ChatMessageResponse",
    "ChatSessionCreate",
    "ChatSessionResponse",
    "ChatRequest",
    "ChatResponse",
    "CitationResponse",
    # Widget
    "WidgetKeyCreate",
    "WidgetKeyResponse",
    "WidgetChatRequest",
    "WidgetChatResponse",
    # Auth
    "Token",
    "TokenData",
    "LoginRequest",
    "RegisterRequest",
]