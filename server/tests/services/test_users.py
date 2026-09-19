"""Test application workflows for Memriva users."""

from typing import Never

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import services.users as users_service
from models import User
from services.users import get_or_create_user


@pytest.mark.anyio
async def test_get_or_create_user_returns_existing_user(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Avoid creating a duplicate when the Firebase identity already exists."""
    session = AsyncSession()
    expected_user = User(
        firebase_uid="firebase-user-123",
        email="person@example.com",
    )

    async def find_user(
        received_session: AsyncSession,
        firebase_uid: str,
    ) -> User:
        assert received_session is session
        assert firebase_uid == "firebase-user-123"
        return expected_user

    async def create_unexpected_user(
        received_session: AsyncSession,
        firebase_uid: str,
        email: str,
    ) -> Never:
        raise AssertionError("An existing user must not be created again.")

    monkeypatch.setattr(users_service, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(users_service, "create_user", create_unexpected_user)

    try:
        user = await get_or_create_user(
            session,
            firebase_uid="firebase-user-123",
            email="person@example.com",
        )
    finally:
        await session.close()

    assert user is expected_user


@pytest.mark.anyio
async def test_get_or_create_user_creates_missing_user(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Create a user when no account owns the Firebase identity."""
    session = AsyncSession()
    expected_user = User(
        firebase_uid="firebase-user-123",
        email="person@example.com",
    )

    async def find_user(
        received_session: AsyncSession,
        firebase_uid: str,
    ) -> None:
        assert received_session is session
        assert firebase_uid == "firebase-user-123"

    async def create_missing_user(
        received_session: AsyncSession,
        firebase_uid: str,
        email: str,
    ) -> User:
        assert received_session is session
        assert firebase_uid == "firebase-user-123"
        assert email == "person@example.com"
        return expected_user

    monkeypatch.setattr(users_service, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(users_service, "create_user", create_missing_user)

    try:
        user = await get_or_create_user(
            session,
            firebase_uid="firebase-user-123",
            email="person@example.com",
        )
    finally:
        await session.close()

    assert user is expected_user


@pytest.mark.anyio
async def test_get_or_create_user_recovers_from_concurrent_creation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Return the winner when another request creates the same user first."""
    session = AsyncSession()
    concurrently_created_user = User(
        firebase_uid="firebase-user-123",
        email="person@example.com",
    )
    lookup_count = 0

    async def find_user(
        received_session: AsyncSession,
        firebase_uid: str,
    ) -> User | None:
        nonlocal lookup_count
        assert received_session is session
        assert firebase_uid == "firebase-user-123"
        lookup_count += 1
        if lookup_count == 1:
            return None
        return concurrently_created_user

    async def lose_creation_race(
        received_session: AsyncSession,
        firebase_uid: str,
        email: str,
    ) -> Never:
        raise IntegrityError("INSERT", {}, Exception("duplicate identity"))

    monkeypatch.setattr(users_service, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(users_service, "create_user", lose_creation_race)

    try:
        user = await get_or_create_user(
            session,
            firebase_uid="firebase-user-123",
            email="person@example.com",
        )
    finally:
        await session.close()

    assert user is concurrently_created_user
    assert lookup_count == 2


@pytest.mark.anyio
async def test_get_or_create_user_reraises_unrelated_integrity_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fail loudly when an integrity error did not create this Firebase user."""
    session = AsyncSession()

    async def find_user(
        received_session: AsyncSession,
        firebase_uid: str,
    ) -> None:
        assert received_session is session
        assert firebase_uid == "firebase-user-123"

    async def fail_creation(
        received_session: AsyncSession,
        firebase_uid: str,
        email: str,
    ) -> Never:
        raise IntegrityError("INSERT", {}, Exception("duplicate email"))

    monkeypatch.setattr(users_service, "find_user_by_firebase_uid", find_user)
    monkeypatch.setattr(users_service, "create_user", fail_creation)

    try:
        with pytest.raises(IntegrityError):
            await get_or_create_user(
                session,
                firebase_uid="firebase-user-123",
                email="person@example.com",
            )
    finally:
        await session.close()
