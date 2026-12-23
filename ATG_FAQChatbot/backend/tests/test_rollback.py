"""Version rollback tests."""
import pytest
from httpx import AsyncClient


class TestRollback:
    """Test version rollback functionality."""

    async def test_faq_version_increment(self, client: AsyncClient, auth_headers, test_chatbot, test_faq):
        """Test that FAQ version increments on update."""
        # Get initial version
        response = await client.get(
            f"/api/v1/faqs/{test_faq.id}",
            params={"chatbot_id": test_chatbot.id},
            headers=auth_headers,
        )
        initial_version = response.json()["version"]

        # Update FAQ
        response = await client.patch(
            f"/api/v1/faqs/{test_faq.id}",
            params={"chatbot_id": test_chatbot.id},
            json={"answer": "Updated answer"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == initial_version + 1

        # Update again
        response = await client.patch(
            f"/api/v1/faqs/{test_faq.id}",
            params={"chatbot_id": test_chatbot.id},
            json={"answer": "Updated again"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == initial_version + 2

    async def test_faq_publish_creates_version(self, client: AsyncClient, auth_headers, test_chatbot, test_faq, test_session):
        """Test that publishing creates a new version."""
        from app.models.enums import ContentStatus
        from app.models.faq import FAQ
        from sqlalchemy import select

        # First archive the FAQ
        test_faq.status = ContentStatus.ARCHIVED
        await test_session.commit()

        # Publish it
        response = await client.post(
            f"/api/v1/faqs/{test_faq.id}/publish",
            params={"chatbot_id": test_chatbot.id},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "published"
        assert data["version"] > 1  # Version should increment

    async def test_knowledge_chunk_versioning(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test knowledge chunk versioning through ingestion."""
        from app.services.ingestion import IngestionService

        service = IngestionService(test_session)
        result = await service.ingest_file(
            chatbot_id=test_chatbot.id,
            user_id=1,
            file_content=b"Initial content for version 1",
            filename="doc.txt",
        )
        assert result.success

        # Ingest again with updated content
        result2 = await service.ingest_file(
            chatbot_id=test_chatbot.id,
            user_id=1,
            file_content=b"Updated content for version 2",
            filename="doc.txt",
        )
        assert result2.success

        # Both should create chunks
        assert len(result.chunks_created) > 0
        assert len(result2.chunks_created) > 0