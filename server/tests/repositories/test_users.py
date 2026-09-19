"""Test persistence operations for Memriva users."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from models import User
from repositories.users import create_user, find_user_by_firebase_uid


@pytest.mark.anyio
async def test_create_user_adds_and_flushes_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Stage a typed user model and flush it within the caller's transaction."""
    session = AsyncSession()
    flushed = False

    async def flush() -> None:
        nonlocal flushed
        flushed = True

    monkeypatch.setattr(session, "flush", flush)

    try:
        user = await create_user(
            session,
            firebase_uid="firebase-user-123",
            email="person@example.com",
        )

        assert user.firebase_uid == "firebase-user-123"
        assert user.email == "person@example.com"
        assert user in session.new
        assert flushed is True
    finally:
        await session.close()


@pytest.mark.anyio
async def test_find_user_by_firebase_uid_returns_scalar_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Select a user using the stable Firebase UID."""
    session = AsyncSession()
    expected_user = User(
        firebase_uid="firebase-user-123",
        email="person@example.com",
    )
    received_statement: Select[tuple[User]] | None = None

    async def scalar(statement: Select[tuple[User]]) -> User:
        nonlocal received_statement
        received_statement = statement
        return expected_user

    monkeypatch.setattr(session, "scalar", scalar)

    try:
        user = await find_user_by_firebase_uid(session, "firebase-user-123")
    finally:
        await session.close()

    assert user is expected_user
    assert received_statement is not None
    assert received_statement.compile().params == {
        "firebase_uid_1": "firebase-user-123"
    }
