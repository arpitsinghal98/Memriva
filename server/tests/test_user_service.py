"""Verify permanent-user resolution for authenticated external identities."""

import asyncio
from unittest.mock import AsyncMock, patch
from uuid import uuid7

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import User
from services.users import resolve_or_create_user

ISSUER = "https://securetoken.google.com/memriva-dev"
SUBJECT = "firebase-user-id"


def _resolve_user(session: AsyncSession) -> User:
    """Run user resolution with a representative verified identity.

    Args:
        session: Mocked asynchronous SQLAlchemy session used by the service.

    Returns:
        The user returned by the service.
    """
    return asyncio.run(
        resolve_or_create_user(
            session,
            issuer=ISSUER,
            subject=SUBJECT,
            email="person@example.com",
            email_verified=True,
            display_name="Memriva User",
            avatar_url="https://example.com/avatar.png",
        )
    )


@patch("services.users.create_user_with_identity", new_callable=AsyncMock)
@patch("services.users.find_user_by_identity", new_callable=AsyncMock)
def test_resolve_or_create_user_returns_existing_user(
    find_user: AsyncMock,
    create_user: AsyncMock,
) -> None:
    """Return a linked user without starting a write transaction."""
    existing_user = User(id=uuid7(), email="person@example.com")
    find_user.return_value = existing_user
    session = AsyncMock(spec=AsyncSession)

    user = _resolve_user(session)

    assert user is existing_user
    find_user.assert_awaited_once_with(session, ISSUER, SUBJECT)
    create_user.assert_not_awaited()
    session.commit.assert_not_awaited()
    session.rollback.assert_not_awaited()


@patch("services.users.create_user_with_identity", new_callable=AsyncMock)
@patch("services.users.find_user_by_identity", new_callable=AsyncMock)
def test_resolve_or_create_user_commits_new_user(
    find_user: AsyncMock,
    create_user: AsyncMock,
) -> None:
    """Commit the user and identity created for a first login."""
    created_user = User(id=uuid7(), email="person@example.com")
    find_user.return_value = None
    create_user.return_value = created_user
    session = AsyncMock(spec=AsyncSession)

    user = _resolve_user(session)

    assert user is created_user
    create_user.assert_awaited_once_with(
        session,
        issuer=ISSUER,
        subject=SUBJECT,
        email="person@example.com",
        email_verified=True,
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )
    session.commit.assert_awaited_once_with()
    session.rollback.assert_not_awaited()


@patch("services.users.create_user_with_identity", new_callable=AsyncMock)
@patch("services.users.find_user_by_identity", new_callable=AsyncMock)
def test_resolve_or_create_user_recovers_from_concurrent_creation(
    find_user: AsyncMock,
    create_user: AsyncMock,
) -> None:
    """Return the winning request's user after an identity conflict."""
    concurrently_created_user = User(id=uuid7(), email="person@example.com")
    find_user.side_effect = [None, concurrently_created_user]
    create_user.side_effect = IntegrityError("INSERT", {}, Exception("duplicate identity"))
    session = AsyncMock(spec=AsyncSession)

    user = _resolve_user(session)

    assert user is concurrently_created_user
    assert find_user.await_count == 2
    session.rollback.assert_awaited_once_with()
    session.commit.assert_not_awaited()


@patch("services.users.create_user_with_identity", new_callable=AsyncMock)
@patch("services.users.find_user_by_identity", new_callable=AsyncMock)
def test_resolve_or_create_user_preserves_unrelated_integrity_error(
    find_user: AsyncMock,
    create_user: AsyncMock,
) -> None:
    """Raise a creation failure when no competing identity exists."""
    error = IntegrityError("INSERT", {}, Exception("unexpected constraint"))
    find_user.side_effect = [None, None]
    create_user.side_effect = error
    session = AsyncMock(spec=AsyncSession)

    with pytest.raises(IntegrityError) as captured_error:
        _resolve_user(session)

    assert captured_error.value is error
    session.rollback.assert_awaited_once_with()
    session.commit.assert_not_awaited()
