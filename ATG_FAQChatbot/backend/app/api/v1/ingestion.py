"""Ingestion API routes."""
from typing import  List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_current_active_user, get_chatbot, get_chatbot_editor, get_ingestion_api_key
from app.services.ingestion import IngestionService, IngestionResult
from app.models.ingestion_job import IngestionJob
from app.models.chatbot import Chatbot
from app.models.user import User
from app.models.enums import IngestionStatus, IngestionSourceType
from app.models.api_key import APIKey
from app.core.config import settings


router = APIRouter(prefix="/ingestion", tags=["ingestion"])


# Schemas
class IngestionJobCreate(BaseModel):
    name: str
    source_type: IngestionSourceType
    source_config: Optional[dict] = None
    source_url: Optional[str] = None


class IngestionJobResponse(BaseModel):
    id: int
    name: str
    source_type: IngestionSourceType
    status: IngestionStatus
    chatbot_id: int
    created_by: int
    created_at: str
    updated_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    total_items: int
    processed_items: int
    successful_items: int
    failed_items: int
    error_message: Optional[str]
    result_summary: Optional[dict]

    class Config:
        from_attributes = True


class IngestionResultResponse(BaseModel):
    success: bool
    items_processed: int
    items_successful: int
    items_failed: int
    errors: List[dict]
    chunks_created: List[int]
    faqs_created: List[int]


@router.post("/chatbots/{chatbot_id}/csv", response_model=IngestionResultResponse)
async def ingest_csv(
    chatbot_id: int,
    file: UploadFile = File(...),
    name: str = Form("CSV Import"),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Ingest FAQs from CSV file."""
    # Validate file type
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV",
        )

    content = await file.read()
    csv_text = content.decode("utf-8")

    service = IngestionService(db)
    result = await service.ingest_csv(
        chatbot_id=chatbot_id,
        user_id=current_user.id,
        csv_content=csv_text,
        name=name,
    )

    return IngestionResultResponse(
        success=result.success,
        items_processed=result.items_processed,
        items_successful=result.items_successful,
        items_failed=result.items_failed,
        errors=result.errors,
        chunks_created=result.chunks_created,
        faqs_created=result.faqs_created,
    )


@router.post("/chatbots/{chatbot_id}/file", response_model=IngestionResultResponse)
async def ingest_file(
    chatbot_id: int,
    file: UploadFile = File(...),
    name: str = Form(None),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Ingest content from uploaded file."""
    # Validate file size
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE} bytes",
        )

    # Validate extension
    ext = file.filename.split(".")[-1].lower()
    if ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed: {settings.allowed_extensions_list}",
        )

    service = IngestionService(db)
    result = await service.ingest_file(
        chatbot_id=chatbot_id,
        user_id=current_user.id,
        file_content=content,
        filename=file.filename,
        name=name or f"File Upload: {file.filename}",
    )

    return IngestionResultResponse(
        success=result.success,
        items_processed=result.items_processed,
        items_successful=result.items_successful,
        items_failed=result.items_failed,
        errors=result.errors,
        chunks_created=result.chunks_created,
        faqs_created=result.faqs_created,
    )


@router.post("/chatbots/{chatbot_id}/crawl", response_model=IngestionResultResponse)
async def ingest_web_crawl(
    chatbot_id: int,
    start_url: str = Form(...),
    max_pages: int = Form(None),
    name: str = Form(None),
    chatbot: Chatbot = Depends(get_chatbot_editor),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Ingest content from website crawl."""
    service = IngestionService(db)
    result = await service.ingest_web_crawl(
        chatbot_id=chatbot_id,
        user_id=current_user.id,
        start_url=start_url,
        max_pages=max_pages,
        name=name or f"Web Crawl: {start_url}",
    )

    return IngestionResultResponse(
        success=result.success,
        items_processed=result.items_processed,
        items_successful=result.items_successful,
        items_failed=result.items_failed,
        errors=result.errors,
        chunks_created=result.chunks_created,
        faqs_created=result.faqs_created,
    )


@router.get("/chatbots/{chatbot_id}/jobs", response_model=List[IngestionJobResponse])
async def list_ingestion_jobs(
    chatbot_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    status: Optional[IngestionStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List ingestion jobs for a chatbot."""
    service = IngestionService(db)
    jobs = await service.list_jobs(chatbot_id, skip, limit)
    return jobs


@router.get("/chatbots/{chatbot_id}/jobs/{job_id}", response_model=IngestionJobResponse)
async def get_ingestion_job(
    chatbot_id: int,
    job_id: int,
    chatbot: Chatbot = Depends(get_chatbot),
    db: AsyncSession = Depends(get_db),
):
    """Get ingestion job details."""
    service = IngestionService(db)
    job = await service.get_job(job_id, chatbot_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ingestion job not found",
        )
    return job