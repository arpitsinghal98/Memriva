"""Provide SQLAlchemy metadata, async connection pooling, and request sessions."""

from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from core.config import get_database_settings

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base shared by every Memriva SQLAlchemy model.

    The naming convention produces deterministic database constraint names so
    Alembic migrations can modify constraints reliably across environments.
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def require_database_url() -> str:
    """Return the pooled runtime database URL.

    Returns:
        The SQLAlchemy-compatible URL used by normal API and worker traffic.

    Raises:
        RuntimeError: If ``DATABASE_URL`` is not configured.
    """
    database_url = get_database_settings().url
    if not database_url:
        raise RuntimeError("DATABASE_URL is required for database access")
    return database_url


@lru_cache
def get_engine() -> AsyncEngine:
    """Create and cache the process-wide asynchronous SQLAlchemy engine.

    The engine maintains a small connection pool appropriate for a serverless
    Neon pooler. ``pool_pre_ping`` discards connections that became stale while
    the application was idle.

    Returns:
        The shared asynchronous database engine.
    """
    return create_async_engine(
        require_database_url(),
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
    )


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Create and cache the factory used to open database sessions.

    Returns:
        A configured asynchronous session factory bound to the shared engine.
    """
    return async_sessionmaker(
        get_engine(),
        expire_on_commit=False,
    )


async def get_database_session() -> AsyncIterator[AsyncSession]:
    """Yield one database session for a FastAPI request or worker operation.

    The context manager always closes the session. Transaction commit and
    rollback remain explicit responsibilities of the calling service so writes
    cannot be committed accidentally.

    Yields:
        An open asynchronous SQLAlchemy session.
    """
    async with get_session_factory()() as session:
        yield session
