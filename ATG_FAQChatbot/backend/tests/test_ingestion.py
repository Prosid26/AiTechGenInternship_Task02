"""Ingestion tests."""
import pytest
from httpx import AsyncClient
import io


class TestIngestion:
    """Test ingestion endpoints."""

    async def test_ingest_csv(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test CSV ingestion."""
        csv_content = """question,answer,category,tags,priority
What is your return policy?,You can return items within 30 days.,returns,policy,10
How do I contact support?,Email support@example.com,support,contact,5
"""

        files = {"file": ("faqs.csv", io.BytesIO(csv_content.encode()), "text/csv")}
        response = await client.post(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/csv",
            files=files,
            data={"name": "Test CSV Import"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["items_processed"] == 2
        assert data["items_successful"] == 2
        assert len(data["faqs_created"]) == 2

    async def test_ingest_csv_invalid_format(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test CSV ingestion with missing columns."""
        csv_content = """question,answer
Missing category and tags,This will fail
"""

        files = {"file": ("faqs.csv", io.BytesIO(csv_content.encode()), "text/csv")}
        response = await client.post(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/csv",
            files=files,
            headers=auth_headers,
        )
        # Should still work but with defaults
        assert response.status_code == 200

    async def test_ingest_file_txt(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test text file ingestion."""
        text_content = "This is a test document.\nIt has multiple lines.\nAnd some content to index."
        files = {"file": ("document.txt", io.BytesIO(text_content.encode()), "text/plain")}
        response = await client.post(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/file",
            files=files,
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["chunks_created"]

    async def test_ingest_file_too_large(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test file size limit."""
        # Create a file larger than 2MB
        large_content = "x" * (3 * 1024 * 1024)  # 3MB
        files = {"file": ("large.txt", io.BytesIO(large_content.encode()), "text/plain")}
        response = await client.post(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/file",
            files=files,
            headers=auth_headers,
        )
        assert response.status_code == 400
        assert "too large" in response.json()["detail"].lower()

    async def test_ingest_file_invalid_extension(self, client: AsyncClient, auth_headers, test_chatbot):
        """Test invalid file extension."""
        files = {"file": ("test.exe", io.BytesIO(b"binary"), "application/octet-stream")}
        response = await client.post(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/file",
            files=files,
            headers=auth_headers,
        )
        assert response.status_code == 400
        assert "not allowed" in response.json()["detail"].lower()

    async def test_list_ingestion_jobs(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test listing ingestion jobs."""
        from app.models.ingestion_job import IngestionJob
        from app.models.enums import IngestionStatus, IngestionSourceType

        job = IngestionJob(
            name="Test Job",
            source_type=IngestionSourceType.CSV,
            status=IngestionStatus.COMPLETED,
            chatbot_id=test_chatbot.id,
            created_by=1,  # This would be the user ID
        )
        test_session.add(job)
        await test_session.commit()

        response = await client.get(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/jobs",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    async def test_get_ingestion_job(self, client: AsyncClient, auth_headers, test_chatbot, test_session):
        """Test getting ingestion job details."""
        from app.models.ingestion_job import IngestionJob
        from app.models.enums import IngestionStatus, IngestionSourceType

        job = IngestionJob(
            name="Test Job",
            source_type=IngestionSourceType.CSV,
            status=IngestionStatus.COMPLETED,
            chatbot_id=test_chatbot.id,
            created_by=1,
        )
        test_session.add(job)
        await test_session.commit()
        await test_session.refresh(job)

        response = await client.get(
            f"/api/v1/ingestion/chatbots/{test_chatbot.id}/jobs/{job.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == job.id
        assert data["name"] == "Test Job"