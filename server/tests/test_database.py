"""Test creation and cleanup of runtime database sessions."""

import asyncio

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from database import (
    database_engine,
    database_session_factory,
    get_database_session,
)


def test_database_engine_uses_async_psycopg_driver() -> None:
    """Use psycopg's async PostgreSQL driver for the pooled Neon connection."""
    assert database_engine.url.drivername == "postgresql+psycopg"


def test_database_session_factory_preserves_loaded_values() -> None:
    """Keep loaded ORM values usable after a transaction commits."""
    assert database_session_factory.kw["expire_on_commit"] is False


def test_database_dependency_closes_its_session(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Close each request-scoped session when its dependency exits."""
    closed_sessions: list[AsyncSession] = []

    async def record_close(session: AsyncSession) -> None:
        closed_sessions.append(session)

    monkeypatch.setattr(AsyncSession, "close", record_close)

    async def use_session() -> AsyncSession:
        session_iterator = get_database_session()
        session = await anext(session_iterator)
        await session_iterator.aclose()
        return session

    session = asyncio.run(use_session())

    assert closed_sessions == [session]
