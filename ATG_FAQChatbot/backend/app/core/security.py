"""Security utilities for authentication and authorization."""
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from uuid import uuid4

from jose import jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenData(BaseModel):
    """JWT token payload."""

    sub: str  # user_id
    type: str  # access or refresh
    org_id: Optional[int] = None
    chatbot_id: Optional[int] = None
    scopes: List[str] = []
    jti: str  # JWT ID for revocation


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(
    data: dict, expires_delta: Optional[timedelta] = None
) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire, "type": "access", "jti": str(uuid4())})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(
    data: dict, expires_delta: Optional[timedelta] = None
) -> str:
    """Create a JWT refresh token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    to_encode.update({"exp": expire, "type": "refresh", "jti": str(uuid4())})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[TokenData]:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return TokenData(**payload)
    except jwt.JWTError:
        return None


def generate_widget_key() -> str:
    """Generate a unique widget public key."""
    import secrets

    return f"{settings.WIDGET_KEY_PREFIX}_{secrets.token_urlsafe(16)}"


def generate_api_key() -> str:
    """Generate a secure API key."""
    import secrets

    return f"cfq_{secrets.token_urlsafe(32)}"


def generate_secret_key() -> str:
    """Generate a secret key for webhooks."""
    import secrets

    return f"whsec_{secrets.token_urlsafe(32)}"


def hash_token(token: str) -> str:
    """Hash a token for storage."""
    import hashlib

    return hashlib.sha256(token.encode()).hexdigest()


def verify_token_hash(token: str, token_hash: str) -> bool:
    """Verify a token against its hash."""
    import hashlib
    import hmac

    return hmac.compare_digest(hash_token(token), token_hash)


def create_password_reset_token() -> tuple[str, str]:
    """Create a password reset token and its hash."""
    import secrets

    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    return token, token_hash