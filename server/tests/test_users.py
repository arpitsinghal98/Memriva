"""Verify read-only Memriva user lookup by external identity."""

import asyncio
from unittest.mock import AsyncMock
from uuid import uuid7

from sqlalchemy.ext.asyncio import AsyncSession

from models import User
from repositories.users import create_user_with_identity, find_user_by_identity


class _ScalarResult:
    """Provide the scalar-result behavior needed by user lookup tests."""

    def __init__(self, user: User | None) -> None:
        self._user = user

    def scalar_one_or_none(self) -> User | None:
        """Return the configured lookup result.

        Returns:
            The configured Memriva user or ``None``.
        """
        return self._user


def test_create_user_with_identity_adds_both_records_without_committing() -> None:
    """Add a linked user and identity while leaving commit to the caller."""
    session = AsyncMock(spec=AsyncSession)

    user = asyncio.run(
        create_user_with_identity(
            session,
            issuer="https://securetoken.google.com/memriva-dev",
            subject="firebase-user-id",
            email="person@example.com",
            email_verified=True,
            display_name="Memriva User",
            avatar_url="https://example.com/avatar.png",
        )
    )

    assert user.email == "person@example.com"
    assert user.email_verified is True
    assert user.display_name == "Memriva User"
    assert user.avatar_url == "https://example.com/avatar.png"
    assert len(user.auth_identities) == 1

    identity = user.auth_identities[0]
    assert identity.issuer == "https://securetoken.google.com/memriva-dev"
    assert identity.subject == "firebase-user-id"
    assert identity.user is user

    session.add.assert_called_once_with(user)
    session.flush.assert_awaited_once_with()
    session.commit.assert_not_awaited()


def test_find_user_by_identity_returns_linked_user() -> None:
    """Return the user selected by the issuer and subject join."""
    expected_user = User(id=uuid7(), email="person@example.com")
    session = AsyncMock(spec=AsyncSession)
    session.execute.return_value = _ScalarResult(expected_user)

    user = asyncio.run(
        find_user_by_identity(
            session,
            issuer="https://securetoken.google.com/memriva-dev",
            subject="firebase-user-id",
        )
    )

    assert user is expected_user
    session.execute.assert_awaited_once()

    statement = session.execute.await_args.args[0]
    rendered_statement = str(statement.compile(compile_kwargs={"literal_binds": True}))
    assert "JOIN auth_identities" in rendered_statement
    assert "https://securetoken.google.com/memriva-dev" in rendered_statement
    assert "firebase-user-id" in rendered_statement


def test_find_user_by_identity_returns_none_for_unknown_identity() -> None:
    """Return ``None`` when no identity is linked to a Memriva user."""
    session = AsyncMock(spec=AsyncSession)
    session.execute.return_value = _ScalarResult(None)

    user = asyncio.run(
        find_user_by_identity(
            session,
            issuer="https://securetoken.google.com/memriva-dev",
            subject="unknown-firebase-user",
        )
    )

    assert user is None
    session.execute.assert_awaited_once()
