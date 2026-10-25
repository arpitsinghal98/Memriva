"""Test application-level account creation behavior."""

import asyncio
from typing import cast
from unittest.mock import AsyncMock, MagicMock

import pytest
from pydantic import HttpUrl
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import services.accounts as accounts_module
from auth import AuthenticatedIdentity
from models import User
from services import get_or_create_user


def _identity() -> AuthenticatedIdentity:
    """Build a verified identity accepted by the account service."""
    return AuthenticatedIdentity(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        email_verified=True,
        display_name="Memriva User",
        avatar_url=HttpUrl("https://example.com/avatar.png"),
    )


def _user() -> User:
    """Build the user represented by the verified test identity."""
    return User(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )


def _session() -> tuple[AsyncSession, MagicMock]:
    """Build a typed asynchronous session mock."""
    session_mock = MagicMock(spec=AsyncSession)
    session_mock.commit = AsyncMock()
    session_mock.rollback = AsyncMock()
    return cast(AsyncSession, session_mock), session_mock


def test_get_or_create_user_returns_existing_user(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Avoid writes when the Firebase UID already belongs to a user."""
    expected_user = _user()

    async def find_user(
        session: AsyncSession,
        firebase_uid: str,
    ) -> User | None:
        assert firebase_uid == "firebase-user-1"
        return expected_user

    create_mock = AsyncMock()
    monkeypatch.setattr(accounts_module, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(accounts_module, "create_user", create_mock)
    session, session_mock = _session()

    user = asyncio.run(get_or_create_user(session, _identity()))

    assert user is expected_user
    create_mock.assert_not_awaited()
    session_mock.commit.assert_not_awaited()
    session_mock.rollback.assert_not_awaited()


def test_get_or_create_user_creates_and_commits_user(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Persist trusted identity data for a first-time Memriva user."""
    created_user = _user()

    async def find_user(
        session: AsyncSession,
        firebase_uid: str,
    ) -> User | None:
        return None

    create_mock = AsyncMock(return_value=created_user)
    monkeypatch.setattr(accounts_module, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(accounts_module, "create_user", create_mock)
    session, session_mock = _session()

    user = asyncio.run(get_or_create_user(session, _identity()))

    assert user is created_user
    create_mock.assert_awaited_once_with(
        session,
        firebase_uid="firebase-user-1",
        email="user@example.com",
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )
    session_mock.commit.assert_awaited_once_with()
    session_mock.rollback.assert_not_awaited()


def test_get_or_create_user_recovers_from_matching_concurrent_insert(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Return the row committed by another request during a creation race."""
    concurrently_created_user = _user()
    lookup_results = iter((None, concurrently_created_user))

    async def find_user(
        session: AsyncSession,
        firebase_uid: str,
    ) -> User | None:
        return next(lookup_results)

    create_mock = AsyncMock(
        side_effect=IntegrityError("INSERT", {}, Exception("duplicate"))
    )
    monkeypatch.setattr(accounts_module, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(accounts_module, "create_user", create_mock)
    session, session_mock = _session()

    user = asyncio.run(get_or_create_user(session, _identity()))

    assert user is concurrently_created_user
    session_mock.rollback.assert_awaited_once_with()
    session_mock.commit.assert_not_awaited()


def test_get_or_create_user_propagates_unrelated_uniqueness_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fail loudly when an integrity error did not create the requested UID."""

    async def find_user(
        session: AsyncSession,
        firebase_uid: str,
    ) -> User | None:
        return None

    database_error = IntegrityError("INSERT", {}, Exception("email conflict"))
    create_mock = AsyncMock(side_effect=database_error)
    monkeypatch.setattr(accounts_module, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(accounts_module, "create_user", create_mock)
    session, session_mock = _session()

    with pytest.raises(IntegrityError) as error:
        asyncio.run(get_or_create_user(session, _identity()))

    assert error.value is database_error
    session_mock.rollback.assert_awaited_once_with()
    session_mock.commit.assert_not_awaited()
