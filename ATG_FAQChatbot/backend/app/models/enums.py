"""Enumeration types for the application."""
import enum


class UserRole(str, enum.Enum):
    """User roles for RBAC."""

    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class ContentStatus(str, enum.Enum):
    """Content status for review workflow."""

    PENDING_REVIEW = "pending_review"
    PUBLISHED = "published"
    ARCHIVED = "archived"
    REJECTED = "rejected"


class IngestionStatus(str, enum.Enum):
    """Ingestion job status."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class IngestionSourceType(str, enum.Enum):
    """Source type for ingestion."""

    CSV = "csv"
    FILE_UPLOAD = "file_upload"
    WEB_CRAWL = "web_crawl"
    MANUAL = "manual"
    API = "api"


class FeedbackType(str, enum.Enum):
    """Feedback types."""

    HELPFUL = "helpful"
    NOT_HELPFUL = "not_helpful"
    INCORRECT = "incorrect"
    OUTDATED = "outdated"


class HandoffStatus(str, enum.Enum):
    """Support handoff ticket status."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class HandoffPriority(str, enum.Enum):
    """Support handoff priority."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class AnalyticsEventType(str, enum.Enum):
    """Analytics event types."""

    CHAT_STARTED = "chat_started"
    MESSAGE_SENT = "message_sent"
    MESSAGE_RECEIVED = "message_received"
    FEEDBACK_SUBMITTED = "feedback_submitted"
    HANDOFF_REQUESTED = "handoff_requested"
    WIDGET_LOADED = "widget_loaded"
    SEARCH_PERFORMED = "search_performed"
    CONTENT_VIEWED = "content_viewed"


class APIKeyScope(str, enum.Enum):
    """API key scopes."""

    READ = "read"
    WRITE = "write"
    ADMIN = "admin"
    CHAT = "chat"
    INGESTION = "ingestion"
    ANALYTICS = "analytics"