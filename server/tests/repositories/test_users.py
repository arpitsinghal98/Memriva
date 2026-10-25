"""Test user repository database operations."""

import asyncio
from typing import cast
from unittest.mock import AsyncMock, MagicMock

from sqlalchemy.ext.asyncio import AsyncSession

from models import User
from repositories import create_user, find_user_by_firebase_uid


def test_find_user_by_firebase_uid_returns_scalar_result() -> None:
    """Return the user selected by the supplied Firebase UID."""
    expected_user = User(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        display_name=None,
        avatar_url=None,
    )
    session_mock = MagicMock(spec=AsyncSession)
    session_mock.scalar = AsyncMock(return_value=expected_user)
    session = cast(AsyncSession, session_mock)

    user = asyncio.run(find_user_by_firebase_uid(session, "firebase-user-1"))

    assert user is expected_user
    session_mock.scalar.assert_awaited_once()
    await_call = session_mock.scalar.await_args
    assert await_call is not None
    statement = await_call.args[0]
    assert "users.firebase_uid" in str(statement)


def test_find_user_by_firebase_uid_returns_none_when_missing() -> None:
    """Represent an unknown Firebase UID with an explicit None result."""
    session_mock = MagicMock(spec=AsyncSession)
    session_mock.scalar = AsyncMock(return_value=None)
    session = cast(AsyncSession, session_mock)

    user = asyncio.run(find_user_by_firebase_uid(session, "unknown-user"))

    assert user is None


def test_create_user_flushes_and_refreshes_without_committing() -> None:
    """Write a user and load its defaults while leaving commit to the service."""
    session_mock = MagicMock(spec=AsyncSession)
    session_mock.flush = AsyncMock()
    session_mock.refresh = AsyncMock()
    session_mock.commit = AsyncMock()
    session = cast(AsyncSession, session_mock)

    user = asyncio.run(
        create_user(
            session,
            firebase_uid="firebase-user-1",
            email="user@example.com",
            display_name="Memriva User",
            avatar_url="https://example.com/avatar.png",
        )
    )

    assert user.firebase_uid == "firebase-user-1"
    assert user.email == "user@example.com"
    assert user.display_name == "Memriva User"
    assert user.avatar_url == "https://example.com/avatar.png"
    session_mock.add.assert_called_once_with(user)
    session_mock.flush.assert_awaited_once_with()
    session_mock.refresh.assert_awaited_once_with(user)
    session_mock.commit.assert_not_awaited()
