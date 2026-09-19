"""Test the version-one Memriva account API."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

import api.v1.account as account_api
from api.v1.account import AccountResponse
from auth import FirebasePrincipal, get_authenticated_user
from database import get_database_session
from main import app
from models import User


def test_provision_account(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Provision an account using identity supplied by Firebase authentication."""
    session = AsyncSession()
    timestamp = datetime(2026, 9, 19, 12, 0, tzinfo=UTC)
    expected_user = User(
        id=UUID("019960a0-b400-7000-8000-000000000001"),
        firebase_uid="firebase-user-123",
        email="person@example.com",
        created_at=timestamp,
        updated_at=timestamp,
    )

    def authenticate() -> FirebasePrincipal:
        return FirebasePrincipal(
            uid="firebase-user-123",
            email="person@example.com",
        )

    async def provide_session() -> AsyncIterator[AsyncSession]:
        yield session

    async def provision_user(
        received_session: AsyncSession,
        firebase_uid: str,
        email: str,
    ) -> User:
        assert received_session is session
        assert firebase_uid == "firebase-user-123"
        assert email == "person@example.com"
        return expected_user

    app.dependency_overrides[get_authenticated_user] = authenticate
    app.dependency_overrides[get_database_session] = provide_session
    monkeypatch.setattr(account_api, "get_or_create_user", provision_user)

    try:
        response = TestClient(app).put("/api/v1/account")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert AccountResponse.model_validate_json(
        response.text
    ) == AccountResponse.model_validate(expected_user)


def test_provision_account_requires_authentication() -> None:
    """Reject account provisioning when no Firebase ID token is provided."""
    response = TestClient(app).put("/api/v1/account")

    assert response.status_code == 401
