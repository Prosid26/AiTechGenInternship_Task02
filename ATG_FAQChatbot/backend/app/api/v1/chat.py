"""Chat API routes."""
from typing import  List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import (
    get_current_active_user,
    get_chatbot,
    get_chatbot_editor,
    get_widget_key,
    get_chat_api_key,
)
from app.services.chat_service import ChatService, ChatResult
from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.models.chatbot import Chatbot
from app.models.widget_key import WidgetKey
from app.models.api_key import APIKey
from app.models.user import User


router = APIRouter(prefix="/chat", tags=["chat"])


# Schemas
class ChatMessageRequest(BaseModel):
    message: str
    session_id: Optional[int] = None


class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    role: MessageRole
    content: str
    created_at: str
    model_used: Optional[str]
    citations: List[dict]
    verification: dict

    class Config:
        from_attributes = True


class ChatSessionResponse(BaseModel):
    id: int
    title: Optional[str]
    chatbot_id: int
    user_id: Optional[int]
    widget_key_id: Optional[int]
    created_at: str
    updated_at: str
    message_count: int = 0

    class Config:
        from_attributes = True


class ChatSessionCreate(BaseModel):
    title: Optional[str] = None


# Authenticated chat (user)
@router.post("/chatbots/{chatbot_id}/message", response_model=ChatMessageResponse)
async def send_message(
    chatbot_id: int,
    request: ChatMessageRequest,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message and get AI response (authenticated user)."""
    service = ChatService(db)
    result = await service.process_message(
        chatbot_id=chatbot_id,
        user_id=current_user.id,
        message=request.message,
        session_id=request.session_id,
    )

    # Format citations
    citations = []
    for c in result.citations:
        citations.append({
            "id": c.id,
            "source_type": c.source_type,
            "source_id": c.faq_id or c.knowledge_chunk_id,
            "relevance_score": c.relevance_score,
            "snippet": c.snippet,
        })

    return ChatMessageResponse(
        id=result.message.id,
        session_id=result.session_id,
        role=result.message.role,
        content=result.message.content,
        created_at=result.message.created_at.isoformat(),
        model_used=result.message.model_used,
        citations=citations,
        verification={
            "passed": result.verification.passed,
            "escalation_required": result.verification.escalation_required,
            "escalation_reason": result.verification.escalation_reason,
            "contradictions": result.verification.contradictions,
            "freshness_warnings": result.verification.freshness_warnings,
        },
    )


@router.post("/chatbots/{chatbot_id}/message/stream")
async def send_message_stream(
    chatbot_id: int,
    request: ChatMessageRequest,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message and stream AI response (authenticated user)."""
    service = ChatService(db)

    async def event_generator():
        async for chunk in service.process_message_stream(
            chatbot_id=chatbot_id,
            user_id=current_user.id,
            message=request.message,
            session_id=request.session_id,
        ):
            if isinstance(chunk, dict):
                # Final metadata
                yield f"data: {json.dumps(chunk)}\n\n"
            else:
                # Content chunk
                yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"

    from fastapi.responses import StreamingResponse
    import json
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


# Widget chat (public)
@router.post("/widget/chatbots/{chatbot_id}/message", response_model=ChatMessageResponse)
async def widget_send_message(
    chatbot_id: int,
    request: ChatMessageRequest,
    request_obj: Request,
    widget_key: WidgetKey = Depends(get_widget_key),
    db: AsyncSession = Depends(get_db),
):
    """Send a message from widget (public, uses widget key)."""
    # Verify chatbot matches widget key
    if widget_key.chatbot_id != chatbot_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Widget key not valid for this chatbot",
        )

    service = ChatService(db)
    result = await service.process_message(
        chatbot_id=chatbot_id,
        user_id=None,
        message=request.message,
        session_id=request.session_id,
        widget_key_id=widget_key.id,
    )

    # Format citations
    citations = []
    for c in result.citations:
        citations.append({
            "id": c.id,
            "source_type": c.source_type,
            "source_id": c.faq_id or c.knowledge_chunk_id,
            "relevance_score": c.relevance_score,
            "snippet": c.snippet,
        })

    return ChatMessageResponse(
        id=result.message.id,
        session_id=result.session_id,
        role=result.message.role,
        content=result.message.content,
        created_at=result.message.created_at.isoformat(),
        model_used=result.message.model_used,
        citations=citations,
        verification={
            "passed": result.verification.passed,
            "escalation_required": result.verification.escalation_required,
            "escalation_reason": result.verification.escalation_reason,
        },
    )


@router.post("/widget/chatbots/{chatbot_id}/message/stream")
async def widget_send_message_stream(
    chatbot_id: int,
    request: ChatMessageRequest,
    request_obj: Request,
    widget_key: WidgetKey = Depends(get_widget_key),
    db: AsyncSession = Depends(get_db),
):
    """Send a message from widget and stream response."""
    if widget_key.chatbot_id != chatbot_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Widget key not valid for this chatbot",
        )

    service = ChatService(db)

    async def event_generator():
        async for chunk in service.process_message_stream(
            chatbot_id=chatbot_id,
            user_id=None,
            message=request.message,
            session_id=request.session_id,
            widget_key_id=widget_key.id,
        ):
            if isinstance(chunk, dict):
                yield f"data: {json.dumps(chunk)}\n\n"
            else:
                yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"

    import json
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


# API Key chat
@router.post("/api/chatbots/{chatbot_id}/message", response_model=ChatMessageResponse)
async def api_send_message(
    chatbot_id: int,
    request: ChatMessageRequest,
    api_key: APIKey = Depends(get_chat_api_key),
    db: AsyncSession = Depends(get_db),
):
    """Send a message using API key."""
    # Verify chatbot access
    if api_key.chatbot_id and api_key.chatbot_id != chatbot_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API key not valid for this chatbot",
        )

    service = ChatService(db)
    result = await service.process_message(
        chatbot_id=chatbot_id,
        user_id=None,
        message=request.message,
        session_id=request.session_id,
    )

    citations = []
    for c in result.citations:
        citations.append({
            "id": c.id,
            "source_type": c.source_type,
            "source_id": c.faq_id or c.knowledge_chunk_id,
            "relevance_score": c.relevance_score,
            "snippet": c.snippet,
        })

    return ChatMessageResponse(
        id=result.message.id,
        session_id=result.session_id,
        role=result.message.role,
        content=result.message.content,
        created_at=result.message.created_at.isoformat(),
        model_used=result.message.model_used,
        citations=citations,
        verification={
            "passed": result.verification.passed,
            "escalation_required": result.verification.escalation_required,
            "escalation_reason": result.verification.escalation_reason,
        },
    )


# Session management
@router.get("/chatbots/{chatbot_id}/sessions", response_model=List[ChatSessionResponse])
async def list_sessions(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List chat sessions for a chatbot."""
    service = ChatService(db)
    sessions = await service.list_sessions(
        chatbot_id=chatbot_id,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
    )
    return sessions


@router.get("/chatbots/{chatbot_id}/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    chatbot_id: int,
    session_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get chat session with messages."""
    service = ChatService(db)
    session = await service.get_session(session_id, chatbot_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )
    return session


@router.delete("/chatbots/{chatbot_id}/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    chatbot_id: int,
    session_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a chat session."""
    service = ChatService(db)
    session = await service.get_session(session_id, chatbot_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )
    # Check ownership
    if session.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this session",
        )
    await service.delete_session(session)