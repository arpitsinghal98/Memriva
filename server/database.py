"""Provide the runtime PostgreSQL engine and request-scoped sessions."""

from collections.abc import AsyncGenerator

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from config import get_settings


def _create_database_engine() -> AsyncEngine:
    """Create the shared async engine using Memriva's pooled Neon URL."""
    database_url = make_url(get_settings().database_url.get_secret_value()).set(
        drivername="postgresql+psycopg"
    )
    return create_async_engine(database_url, pool_pre_ping=True)


database_engine = _create_database_engine()
database_session_factory = async_sessionmaker(
    bind=database_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_database_session() -> AsyncGenerator[AsyncSession]:
    """Yield one database session and close it after the request finishes."""
    async with database_session_factory() as session:
        yield session
