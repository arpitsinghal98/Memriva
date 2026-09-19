"""Test the database-session dependency lifecycle."""

from types import TracebackType

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

import database as database_module
from database import get_database_session


class _SessionContext:
    """Record entry and exit around one test database session."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.exited = False

    async def __aenter__(self) -> AsyncSession:
        return self.session

    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.exited = True


@pytest.mark.anyio
async def test_get_database_session_yields_and_closes_request_session(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Keep a request session open while yielded and close it afterward."""
    session = AsyncSession()
    context = _SessionContext(session)

    def create_context() -> _SessionContext:
        return context

    monkeypatch.setattr(database_module, "session_factory", create_context)
    dependency = get_database_session()

    assert await anext(dependency) is session
    assert context.exited is False

    with pytest.raises(StopAsyncIteration):
        await anext(dependency)

    assert context.exited is True
    await session.close()
