"""Handoff tests."""
import pytest
from httpx import AsyncClient


class TestHandoffs:
    """Test handoff endpoints."""

    async def test_create_handoff_authenticated(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test creating handoff as authenticated user."""
        from app.models.chat import ChatSession

        session = ChatSession(chatbot_id=test_chatbot.id, user_id=1)
        test_session.add(session)
        await test_session.commit()
        await test_session.refresh(session)

        response = await client.post(
            f"/api/v1/handoffs/chatbots/{test_chatbot.id}",
            json={
                "title": "Need human assistance",
                "description": "Customer has complex issue",
                "priority": "high",
                "session_id": session.id,
                "user_question": "How do I handle a damaged item?",
                "bot_response": "Please contact support for damaged items.",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Need human assistance"
        assert data["priority"] == "high"
        assert data["status"] == "open"

    async def test_create_handoff_widget(self, client: AsyncClient, test_chatbot, test_session):
        """Test creating handoff from widget."""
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
            f"/api/v1/handoffs/widget/chatbots/{test_chatbot.id}",
            json={
                "title": "Widget user needs help",
                "contact_email": "customer@example.com",
                "contact_name": "John Doe",
            },
            headers={"X-Widget-Key": widget_key.public_key},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["contact_email"] == "customer@example.com"
        assert data["contact_name"] == "John Doe"

    async def test_list_handoffs(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test listing handoffs."""
        from app.models.handoff import HandoffTicket
        from app.models.enums import HandoffStatus, HandoffPriority

        handoff = HandoffTicket(
            title="Test Handoff",
            chatbot_id=test_chatbot.id,
            status=HandoffStatus.OPEN,
            priority=HandoffPriority.MEDIUM,
        )
        test_session.add(handoff)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/handoffs/chatbots/{test_chatbot.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_update_handoff(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test updating handoff."""
        from app.models.handoff import HandoffTicket
        from app.models.enums import HandoffStatus, HandoffPriority

        handoff = HandoffTicket(
            title="Test Handoff",
            chatbot_id=test_chatbot.id,
            status=HandoffStatus.OPEN,
            priority=HandoffPriority.MEDIUM,
        )
        test_session.add(handoff)
        await test_session.commit()
        await test_session.refresh(handoff)

        response = await client.patch(
            f"/api/v1/handoffs/{handoff.id}",
            params={"chatbot_id": test_chatbot.id},
            json={
                "status": "in_progress",
                "priority": "high",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "in_progress"
        assert data["priority"] == "high"

    async def test_assign_handoff(self, client: AsyncClient, auth_headers, test_chatbot, test_user, test_session):
        """Test assigning handoff to user."""
        from app.models.handoff import HandoffTicket
        from app.models.enums import HandoffStatus, HandoffPriority

        handoff = HandoffTicket(
            title="Test Handoff",
            chatbot_id=test_chatbot.id,
            status=HandoffStatus.OPEN,
        )
        test_session.add(handoff)
        await test_session.commit()
        await test_session.refresh(handoff)

        response = await client.post(
            f"/api/v1/handoffs/{handoff.id}/assign",
            params={"chatbot_id": test_chatbot.id, "user_id": test_user.id},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["assigned_to"] == test_user.id
        assert data["status"] == "in_progress"

    async def test_resolve_handoff(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test resolving handoff."""
        from app.models.handoff import HandoffTicket
        from app.models.enums import HandoffStatus

        handoff = HandoffTicket(
            title="Test Handoff",
            chatbot_id=test_chatbot.id,
            status=HandoffStatus.IN_PROGRESS,
        )
        test_session.add(handoff)
        await test_session.commit()
        await test_session.refresh(handoff)

        response = await client.post(
            f"/api/v1/handoffs/{handoff.id}/resolve",
            params={"chatbot_id": test_chatbot.id},
            json={
                "resolution": "Issue resolved by replacing the item.",
                "resolution_summary": "Item replaced, customer satisfied",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "resolved"
        assert data["resolution"] == "Issue resolved by replacing the item."
        assert data["resolved_at"] is not None