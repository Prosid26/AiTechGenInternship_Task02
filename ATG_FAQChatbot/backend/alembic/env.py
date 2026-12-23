import os
import sys
from logging.config import fileConfig
from pathlib import Path

from sqlalchemy import create_engine, engine_from_config, pool
from sqlalchemy.engine import URL

from alembic import context

# Add the app directory to the path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.core.database import Base
from app.models import (  # noqa: F401
    user,
    organization,
    organization_member,
    chatbot,
    faq,
    knowledge_chunk,
    ingestion_job,
    chat,
    widget_key,
    feedback,
    handoff,
    analytics,
    api_key,
    webhook,
    refresh_token,
    password_reset,
)

# this is the Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata for autogenerate
target_metadata = Base.metadata


def get_sync_database_url() -> str:
    """
    Get synchronous database URL for migrations from settings.
    Uses the sync-normalized URL (psycopg v3 driver for PostgreSQL).
    """
    return settings.database_url_sync


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = get_sync_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    sync_url = get_sync_database_url()

    # Use create_engine directly for SQLite to avoid async dialect issues
    if sync_url.startswith("sqlite"):
        connectable = create_engine(sync_url, poolclass=pool.NullPool)
    else:
        configuration = config.get_section(config.config_ini_section)
        configuration["sqlalchemy.url"] = sync_url
        connectable = engine_from_config(
            configuration,
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
        )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()