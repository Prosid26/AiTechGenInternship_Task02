"""Health check API routes."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import get_db
from app.core.config import settings


router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """
    Basic health check endpoint (liveness probe).
    Does not check database connectivity.
    """
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "citefaq-api",
        "version": "1.0.0",
    }


@router.get("/api/v1/health")
async def detailed_health_check(db: AsyncSession = Depends(get_db)):
    """
    Detailed health check endpoint (readiness probe).
    Checks database connectivity and service status.
    """
    db_status = "healthy"
    db_error = None

    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = "unhealthy"
        db_error = str(e)

    # Determine overall status
    overall_status = "healthy" if db_status == "healthy" else "degraded"

    # Get LLM provider info
    provider = "none"
    if settings.OPENAI_API_KEY:
        provider = "openai"
    elif settings.ANTHROPIC_API_KEY:
        provider = "anthropic"
    elif settings.AZURE_OPENAI_ENDPOINT and settings.AZURE_OPENAI_API_KEY:
        provider = "azure_openai"
    elif settings.CUSTOM_LLM_ENDPOINT and settings.CUSTOM_LLM_API_KEY:
        provider = "custom"

    return {
        "status": overall_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "citefaq-api",
        "version": "1.0.0",
        "database": {
            "status": db_status,
            "error": db_error,
        },
        "llm_provider": {
            "configured": settings.has_llm_provider,
            "provider": provider,
            "model": (
                settings.OPENAI_MODEL if provider == "openai"
                else settings.ANTHROPIC_MODEL if provider == "anthropic"
                else settings.AZURE_OPENAI_DEPLOYMENT if provider == "azure_openai"
                else settings.CUSTOM_LLM_MODEL if provider == "custom"
                else "none"
            ),
        },
        "features": {
            "embeddings": settings.OPENAI_API_KEY is not None,
            "vector_search": True,  # pgvector
            "fts": True,  # PostgreSQL FTS
            "tfidf": True,  # scikit-learn
            "web_crawl": True,
            "prompt_injection_detection": settings.ENABLE_PROMPT_INJECTION_DETECTION,
            "contradiction_detection": settings.ENABLE_CONTRADICTION_DETECTION,
            "freshness_enforcement": settings.ENFORCE_FRESHNESS,
        },
    }