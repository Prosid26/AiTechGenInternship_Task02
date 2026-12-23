"""Feedback tests."""
import pytest
from httpx import AsyncClient


class TestFeedback:
    """Test feedback endpoints."""

    async def test_submit_feedback_authenticated(self, client: AsyncClient, auth_headers, test_chatbot, test_faq, test_session):
        """Test submitting feedback as authenticated user."""
        from app.models.chat import ChatMessage, ChatSession, MessageRole

        # Create a session and message
        session = ChatSession(chatbot_id=test_chatbot.id, user_id=1)
        test_session.add(session)
        await test_session.flush()

        message = ChatMessage(
            session_id=session.id,
            role=MessageRole.ASSISTANT,
            content="You can return items within 30 days.",
        )
        test_session.add(message)
        await test_session.commit()
        await test_session.refresh(message)

        response = await client.post(
            f"/api/v1/feedback/chatbots/{test_chatbot.id}",
            json={
                "feedback_type": "helpful",
                "comment": "Great answer!",
                "message_id": message.id,
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["feedback_type"] == "helpful"
        assert data["comment"] == "Great answer!"

    async def test_submit_feedback_widget(self, client: AsyncClient, test_chatbot, test_faq, test_session):
        """Test submitting feedback from widget."""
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

        from app.models.chat import ChatMessage, ChatSession, MessageRole

        session = ChatSession(chatbot_id=test_chatbot.id, widget_key_id=widget_key.id)
        test_session.add(session)
        await test_session.flush()

        message = ChatMessage(
            session_id=session.id,
            role=MessageRole.ASSISTANT,
            content="Test answer",
        )
        test_session.add(message)
        await test_session.commit()
        await test_session.refresh(message)

        response = await client.post(
            f"/api/v1/feedback/widget/chatbots/{test_chatbot.id}",
            json={
                "feedback_type": "not_helpful",
                "message_id": message.id,
            },
            headers={"X-Widget-Key": widget_key.public_key},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["feedback_type"] == "not_helpful"

    async def test_list_feedback(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test listing feedback."""
        from app.models.feedback import Feedback
        from app.models.enums import FeedbackType

        feedback = Feedback(
            feedback_type=FeedbackType.HELPFUL,
            chatbot_id=test_chatbot.id,
            comment="Good!",
        )
        test_session.add(feedback)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/feedback/chatbots/{test_chatbot.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_feedback_summary(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test feedback summary."""
        from app.models.feedback import Feedback
        from app.models.enums import FeedbackType

        # Add various feedback
        for ftype in [FeedbackType.HELPFUL, FeedbackType.HELPFUL, FeedbackType.NOT_HELPFUL, FeedbackType.INCORRECT]:
            fb = Feedback(feedback_type=ftype, chatbot_id=test_chatbot.id)
            test_session.add(fb)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/feedback/chatbots/{test_chatbot.id}/summary",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 4
        assert data["helpful"] == 2
        assert data["not_helpful"] == 1
        assert data["incorrect"] == 1
        assert data["helpful_rate"] == 0.5