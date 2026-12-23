"""Embedding service for generating vector embeddings."""
from typing import  Optional, List
from openai import AsyncOpenAI

from app.core.config import settings


class EmbeddingService:
    """Service for generating text embeddings."""

    def __init__(self):
        self._client: Optional[AsyncOpenAI] = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize OpenAI client for embeddings."""
        if settings.OPENAI_API_KEY:
            self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    @property
    def is_configured(self) -> bool:
        """Check if embedding service is configured."""
        return self._client is not None

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for a single text."""
        if not self.is_configured:
            return None

        try:
            response = await self._client.embeddings.create(
                model=settings.EMBEDDING_MODEL,
                input=text,
                dimensions=settings.EMBEDDING_DIMENSIONS,
            )
            return response.data[0].embedding
        except Exception:
            return None

    async def generate_embeddings(self, texts: List[str]) -> List[Optional[List[float]]]:
        """Generate embeddings for multiple texts."""
        if not self.is_configured:
            return [None] * len(texts)

        try:
            response = await self._client.embeddings.create(
                model=settings.EMBEDDING_MODEL,
                input=texts,
                dimensions=settings.EMBEDDING_DIMENSIONS,
            )
            return [d.embedding for d in response.data]
        except Exception:
            return [None] * len(texts)