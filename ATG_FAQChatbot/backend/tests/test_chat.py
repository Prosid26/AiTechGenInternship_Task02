"""Chat tests."""
import pytest
from httpx import AsyncClient
import json


class TestChat:
    """Test chat endpoints."""

    async def test_send_message(self, client: AsyncClient, auth_headers, test_chatbot, test_faq):
        """Test sending a chat message."""
        response = await client.post(
            f"/api/v1/chat/chatbots/{test_chatbot.id}/message",
            json={
                "message": "What is the return policy?",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert "citations" in data
        assert "verification" in data
        assert data["role"] == "assistant"

    async def test_send_message_creates_session(self, client: AsyncClient, auth_headers, test_chatbot, test_faq):
        """Test that sending message creates a session."""
        response = await client.post(
            f"/api/v1/chat/chatbots/{test_chatbot.id}/message",
            json={
                "message": "Hello, what can you help with?",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data

    async def test_send_message_uses_existing_session(self, client: AsyncClient, auth_headers, test_chatbot, test_faq, test_session):
        """Test sending message with existing session."""
        from app.models.chat import ChatSession

        session = ChatSession(
            chatbot_id=test_chatbot.id,
            user_id=1,
        )
        test_session.add(session)
        await test_session.commit()
        await test_session.refresh(session)

        response = await client.post(
            f"/api/v1/chat/chatbots/{test_chatbot.id}/message",
            json={
                "message": "Follow up question",
                "session_id": session.id,
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == session.id

    async def test_list_sessions(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test listing chat sessions."""
        from app.models.chat import ChatSession

        session = ChatSession(
            chatbot_id=test_chatbot.id,
            user_id=1,
            title="Test Session",
        )
        test_session.add(session)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/chat/chatbots/{test_chatbot.id}/sessions",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_get_session(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test getting chat session with messages."""
        from app.models.chat import ChatSession, ChatMessage, MessageRole

        session = ChatSession(
            chatbot_id=test_chatbot.id,
            user_id=1,
            title="Test Session",
        )
        test_session.add(session)
        await test_session.flush()

        user_msg = ChatMessage(
            session_id=session.id,
            role=MessageRole.USER,
            content="Hello",
        )
        assistant_msg = ChatMessage(
            session_id=session.id,
            role=MessageRole.ASSISTANT,
            content="Hi there!",
        )
        test_session.add_all([user_msg, assistant_msg])
        await test_session.commit()
        await test_session.refresh(session)

        response = await client.get(
            f"/api/v1/chat/chatbots/{test_chatbot.id}/sessions/{session.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == session.id
        assert data["title"] == "Test Session"

    async def test_delete_session(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test deleting a chat session."""
        from app.models.chat import ChatSession

        session = ChatSession(
            chatbot_id=test_chatbot.id,
            user_id=1,
        )
        test_session.add(session)
        await test_session.commit()
        await test_session.refresh(session)

        response = await client.delete(
            f"/api/v1/chat/chatbots/{test_chatbot.id}/sessions/{session.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204

    async def test_widget_chat(self, client: AsyncClient, test_chatbot, test_faq, test_session):
        """Test widget chat (public)."""
        from app.models.widget_key import WidgetKey
        import secrets

        widget_key = WidgetKey(
            public_key=f"cfq_pub_{secrets.token_urlsafe(16)}",
            secret_key=f"cfq_sec_{secrets.token_urlsafe(32)}",
            name="Test Widget",
            chatbot_id=test_chatbot.id,
            allowed_origins=["*"],
        )
        test_session.add(widget_key)
        await test_session.commit()
        await test_session.refresh(widget_key)

        response = await client.post(
            f"/api/v1/chat/widget/chatbots/{test_chatbot.id}/message",
            json={"message": "What is the return policy?"},
            headers={"X-Widget-Key": widget_key.public_key},
        )
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert "citations" in data

    async def test_widget_chat_invalid_key(self, client: AsyncClient, test_chatbot):
        """Test widget chat with invalid key."""
        response = await client.post(
            f"/api/v1/chat/widget/chatbots/{test_chatbot.id}/message",
            json={"message": "Hello"},
            headers={"X-Widget-Key": "cfq_pub_invalid"},
        )
        assert response.status_code == 401

    async def test_api_key_chat(self, client: AsyncClient, test_chatbot, test_faq, test_session):
        """Test chat with API key."""
        from app.models.api_key import APIKey
        from app.core.security import generate_api_key, hash_token
        from app.models.enums import APIKeyScope

        raw_key = generate_api_key()
        key_hash = hash_token(raw_key)

        api_key = APIKey(
            name="Test API Key",
            key_hash=key_hash,
            key_prefix=raw_key[:12],
            scopes=[APIKeyScope.CHAT, APIKeyScope.READ],
            organization_id=test_chatbot.organization_id,
            chatbot_id=test_chatbot.id,
            created_by=1,
        )
        test_session.add(api_key)
        await test_session.commit()

        response = await client.post(
            f"/api/v1/chat/api/chatbots/{test_chatbot.id}/message",
            json={"message": "What is the return policy?"},
            headers={"X-API-Key": raw_key},
        )
        assert response.status_code == 200
        data = response.json()
        assert "content" in data