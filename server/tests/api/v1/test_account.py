"""Test the version-one account API contract."""

from datetime import UTC, datetime
from typing import cast
from unittest.mock import MagicMock
from uuid import uuid7

import pytest
from fastapi.testclient import TestClient
from pydantic import HttpUrl, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

import api.v1.account as account_module
from api.v1 import AccountResponse
from auth import AuthenticatedIdentity, get_authenticated_identity
from database import get_database_session
from main import app
from models import User


def test_account_response_validates_from_user_model() -> None:
    """Expose public account fields while omitting Firebase internals."""
    account_id = uuid7()
    created_at = datetime(2026, 10, 25, 7, 0, tzinfo=UTC)
    updated_at = datetime(2026, 10, 25, 8, 0, tzinfo=UTC)
    user = User(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )
    user.id = account_id
    user.created_at = created_at
    user.updated_at = updated_at

    response = AccountResponse.model_validate(user)

    assert response.id == account_id
    assert response.email == "user@example.com"
    assert response.display_name == "Memriva User"
    assert str(response.avatar_url) == "https://example.com/avatar.png"
    assert response.created_at == created_at
    assert response.updated_at == updated_at
    assert "firebase_uid" not in response.model_dump()


def test_account_response_is_immutable() -> None:
    """Prevent accidental response mutation after validation."""
    response = AccountResponse(
        id=uuid7(),
        email="user@example.com",
        display_name=None,
        avatar_url=None,
        created_at=datetime(2026, 10, 25, 7, 0, tzinfo=UTC),
        updated_at=datetime(2026, 10, 25, 7, 0, tzinfo=UTC),
    )

    field_name = "display_name"
    with pytest.raises(ValidationError):
        setattr(response, field_name, "Changed")


def test_upsert_account_returns_authenticated_users_account(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Connect authentication, persistence, and the public account response."""
    identity = AuthenticatedIdentity(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        email_verified=True,
        display_name="Memriva User",
        avatar_url=HttpUrl("https://example.com/avatar.png"),
    )
    account_id = uuid7()
    timestamp = datetime(2026, 10, 25, 7, 0, tzinfo=UTC)
    user = User(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )
    user.id = account_id
    user.created_at = timestamp
    user.updated_at = timestamp
    session = cast(AsyncSession, MagicMock(spec=AsyncSession))

    async def account_service(
        received_session: AsyncSession,
        received_identity: AuthenticatedIdentity,
    ) -> User:
        assert received_session is session
        assert received_identity is identity
        return user

    monkeypatch.setattr(account_module, "get_or_create_user", account_service)
    app.dependency_overrides[get_authenticated_identity] = lambda: identity
    app.dependency_overrides[get_database_session] = lambda: session

    try:
        with TestClient(app) as client:
            response = client.put("/v1/account")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {
        "id": str(account_id),
        "email": "user@example.com",
        "display_name": "Memriva User",
        "avatar_url": "https://example.com/avatar.png",
        "created_at": "2026-10-25T07:00:00Z",
        "updated_at": "2026-10-25T07:00:00Z",
    }


def test_upsert_account_requires_authentication() -> None:
    """Reject account access when no Firebase Bearer token is supplied."""
    with TestClient(app) as client:
        response = client.put("/v1/account")

    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication credentials are required"}
    assert response.headers["www-authenticate"] == "Bearer"
