from functools import lru_cache
from typing import Optional, List
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+psycopg://citefaq:citefaq_dev_password@localhost:5432/citefaq",
        description="PostgreSQL connection URL",
    )

    # Security
    SECRET_KEY: str = Field(
        default="dev-secret-key-change-in-production-min-32-chars",
        description="JWT signing secret key",
    )
    SESSION_SECRET: str = Field(
        default="dev-session-secret-change-in-production-min-32-chars",
        description="Session cookie secret key",
    )
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30, description="Access token expiration in minutes"
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=30, description="Refresh token expiration in days"
    )

    # API
    API_HOST: str = Field(default="0.0.0.0", description="API host")
    API_PORT: int = Field(default=8000, description="API port")
    API_RELOAD: bool = Field(default=True, description="Enable auto-reload")

    # CORS
    FRONTEND_URL: str = Field(
        default="http://localhost:5173", description="Frontend URL for CORS"
    )
    WIDGET_ORIGIN: str = Field(
        default="http://localhost:5173", description="Widget origin for CORS"
    )

    # LLM Provider (none | openai | anthropic | custom)
    LLM_PROVIDER: str = Field(
        default="none", description="LLM provider: none, openai, anthropic, custom"
    )

    # OpenAI
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API key")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", description="OpenAI model")

    # Anthropic
    ANTHROPIC_API_KEY: Optional[str] = Field(
        default=None, description="Anthropic API key"
    )
    ANTHROPIC_MODEL: str = Field(
        default="claude-3-haiku-20240307", description="Anthropic model"
    )

    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: Optional[str] = Field(
        default=None, description="Azure OpenAI endpoint"
    )
    AZURE_OPENAI_API_KEY: Optional[str] = Field(
        default=None, description="Azure OpenAI API key"
    )
    AZURE_OPENAI_DEPLOYMENT: Optional[str] = Field(
        default=None, description="Azure OpenAI deployment name"
    )
    AZURE_OPENAI_API_VERSION: str = Field(
        default="2024-02-15-preview", description="Azure OpenAI API version"
    )

    # Custom LLM
    CUSTOM_LLM_ENDPOINT: Optional[str] = Field(
        default=None, description="Custom LLM endpoint"
    )
    CUSTOM_LLM_API_KEY: Optional[str] = Field(
        default=None, description="Custom LLM API key"
    )
    CUSTOM_LLM_MODEL: str = Field(default="custom", description="Custom LLM model")

    # Embedding
    EMBEDDING_MODEL: str = Field(
        default="text-embedding-3-small", description="Embedding model"
    )
    EMBEDDING_DIMENSIONS: int = Field(default=1536, description="Embedding dimensions")

    # Vector Search
    VECTOR_SIMILARITY_THRESHOLD: float = Field(
        default=0.7, description="Minimum similarity threshold for vector search"
    )
    MAX_SEARCH_RESULTS: int = Field(default=5, description="Max search results")

    # Retrieval
    FTS_LANGUAGE: str = Field(default="english", description="PostgreSQL FTS language")
    TFIDF_NGRAM_RANGE: str = Field(default="2,5", description="Character n-gram range for TF-IDF")
    TFIDF_MAX_FEATURES: int = Field(default=10000, description="Max TF-IDF features")
    RETRIEVAL_HYBRID_WEIGHT: float = Field(default=0.5, description="Weight for FTS vs TF-IDF hybrid")

    # Freshness
    CONTENT_TTL_DAYS: int = Field(default=365, description="Content TTL in days")
    ENFORCE_FRESHNESS: bool = Field(default=True, description="Enforce content freshness")

    # Contradiction Detection
    ENABLE_CONTRADICTION_DETECTION: bool = Field(
        default=True, description="Enable contradiction detection"
    )
    CONTRADICTION_THRESHOLD: float = Field(
        default=0.85, description="Similarity threshold for contradiction detection"
    )

    # Ingestion
    MAX_UPLOAD_SIZE: int = Field(default=2_000_000, description="Max upload size in bytes")
    ALLOWED_EXTENSIONS: str = Field(default="txt,md,csv,json,html", description="Allowed file extensions")
    SSRF_BLOCK_PRIVATE_IPS: bool = Field(default=True, description="Block private IPs in crawls")
    SSRF_BLOCK_LOCALHOST: bool = Field(default=True, description="Block localhost in crawls")
    SSRF_BLOCK_METADATA: bool = Field(default=True, description="Block metadata endpoints in crawls")
    CRAWL_TIMEOUT: int = Field(default=30, description="Crawl timeout in seconds")
    CRAWL_MAX_PAGES: int = Field(default=100, description="Max pages to crawl")

    # Prompt Injection
    ENABLE_PROMPT_INJECTION_DETECTION: bool = Field(
        default=True, description="Enable prompt injection detection"
    )
    PROMPT_INJECTION_THRESHOLD: float = Field(
        default=0.7, description="Prompt injection detection threshold"
    )

    # Admin Key
    ENABLE_LEGACY_ADMIN_KEY: bool = Field(
        default=False, description="Enable legacy admin key for development"
    )
    ADMIN_KEY: Optional[str] = Field(default=None, description="Legacy admin key")

    # Widget
    DEFAULT_WORKSPACE_SLUG: str = Field(
        default="default", description="Default workspace slug"
    )
    WIDGET_KEY_PREFIX: str = Field(
        default="cfq_pub", description="Widget public key prefix"
    )

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(default=100, description="Rate limit requests per minute")
    RATE_LIMIT_WINDOW: int = Field(default=60, description="Rate limit window in seconds")

    # Analytics
    ANALYTICS_RETENTION_DAYS: int = Field(default=90, description="Analytics retention days")
    ENABLE_ANALYTICS: bool = Field(default=True, description="Enable analytics collection")

    @property
    def cors_origins(self) -> List[str]:
        """Get CORS origins list."""
        origins = [self.FRONTEND_URL, self.WIDGET_ORIGIN]
        origins.extend(
            [
                "http://localhost:3000",
                "http://localhost:5173",
                "http://127.0.0.1:3000",
                "http://127.0.0.1:5173",
            ]
        )
        return list(set(origins))

    @property
    def has_llm_provider(self) -> bool:
        """Check if at least one LLM provider is configured."""
        if self.LLM_PROVIDER == "none":
            return False
        return bool(
            self.OPENAI_API_KEY
            or self.ANTHROPIC_API_KEY
            or (self.AZURE_OPENAI_ENDPOINT and self.AZURE_OPENAI_API_KEY)
            or (self.CUSTOM_LLM_ENDPOINT and self.CUSTOM_LLM_API_KEY)
        )

    @property
    def tfidf_ngram_range(self) -> tuple:
        """Parse ngram range from string."""
        parts = self.TFIDF_NGRAM_RANGE.split(",")
        return (int(parts[0]), int(parts[1]))

    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as list."""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",")]

    @property
    def database_url_async(self) -> str:
        """
        Get database URL normalized for async engine (asyncpg driver).
        Converts postgres:// or postgresql:// to postgresql+asyncpg://
        """
        url = self.DATABASE_URL
        # Handle SQLite
        if url.startswith("sqlite"):
            # If already has aiosqlite, return as-is
            if url.startswith("sqlite+aiosqlite://"):
                return url
            # If bare sqlite://, add aiosqlite driver
            if url.startswith("sqlite://"):
                return url.replace("sqlite://", "sqlite+aiosqlite://", 1)
            return url
        # Handle PostgreSQL
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+asyncpg://", 1)
        if url.startswith("postgresql://") and "+asyncpg" not in url and "+psycopg" not in url:
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        # If already has asyncpg driver, return as-is
        if url.startswith("postgresql+asyncpg://"):
            return url
        # If has psycopg driver, convert to asyncpg for async engine
        if url.startswith("postgresql+psycopg://"):
            return url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
        return url

    @property
    def database_url_sync(self) -> str:
        """
        Get database URL normalized for sync engine (psycopg v3 driver).
        Converts postgres:// or postgresql:// to postgresql+psycopg://
        """
        url = self.DATABASE_URL
        # Handle SQLite
        if url.startswith("sqlite"):
            # If already bare sqlite://, return as-is
            if url.startswith("sqlite://") and not url.startswith("sqlite+aiosqlite://"):
                return url
            # If has aiosqlite, convert to bare sqlite
            if url.startswith("sqlite+aiosqlite://"):
                return url.replace("sqlite+aiosqlite://", "sqlite://", 1)
            return url
        # Handle PostgreSQL
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+psycopg://", 1)
        if url.startswith("postgresql://") and "+psycopg" not in url and "+asyncpg" not in url:
            return url.replace("postgresql://", "postgresql+psycopg://", 1)
        # If already has psycopg driver, return as-is
        if url.startswith("postgresql+psycopg://"):
            return url
        # If has asyncpg driver, convert to psycopg for sync engine
        if url.startswith("postgresql+asyncpg://"):
            return url.replace("postgresql+asyncpg://", "postgresql+psycopg://", 1)
        return url


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()