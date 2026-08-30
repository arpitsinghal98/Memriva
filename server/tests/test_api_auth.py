"""Verify HTTP bearer-token handling at the FastAPI dependency boundary."""

import asyncio
from typing import Annotated
from unittest.mock import AsyncMock
from uuid import uuid7

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from api import auth as api_auth
from core.auth import FirebaseUnavailableError, InvalidFirebaseTokenError
from models import User

app = FastAPI()


@app.get("/protected")
def protected_endpoint(
    current_user: Annotated[api_auth.FirebaseClaims, Depends(api_auth.get_firebase_claims)],
) -> dict[str, str]:
    """Expose a minimal protected endpoint used only by authentication tests."""
    return {"uid": current_user.subject}


client = TestClient(app)


def test_missing_bearer_token_is_unauthorized() -> None:
    """Reject a protected request that omits bearer credentials."""
    response = client.get("/protected")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_valid_bearer_token_returns_current_user(monkeypatch: pytest.MonkeyPatch) -> None:
    """Return verified identity claims for a valid bearer token."""

    def verify_token(token: str) -> dict[str, str | bool]:
        assert token == "valid-token"
        return {
            "iss": "https://securetoken.google.com/memriva-dev",
            "sub": "firebase-user-id",
            "email": "person@example.com",
            "email_verified": True,
        }

    monkeypatch.setattr(api_auth, "verify_firebase_id_token", verify_token)

    response = client.get(
        "/protected",
        headers={"Authorization": "Bearer valid-token"},
    )

    assert response.status_code == 200
    assert response.json() == {"uid": "firebase-user-id"}


def test_missing_required_email_claim_is_unauthorized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reject a verified Firebase token that cannot identify an account email."""

    def verify_token(_token: str) -> dict[str, str | bool]:
        return {
            "iss": "https://securetoken.google.com/memriva-dev",
            "sub": "firebase-user-id",
            "email_verified": False,
        }

    monkeypatch.setattr(api_auth, "verify_firebase_id_token", verify_token)

    response = client.get(
        "/protected",
        headers={"Authorization": "Bearer valid-token"},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_invalid_bearer_token_is_unauthorized(monkeypatch: pytest.MonkeyPatch) -> None:
    """Translate invalid Firebase tokens into an HTTP 401 response."""

    def reject_token(token: str) -> None:
        raise InvalidFirebaseTokenError(token)

    monkeypatch.setattr(api_auth, "verify_firebase_id_token", reject_token)

    response = client.get(
        "/protected",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_firebase_unavailability_returns_service_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Return HTTP 503 when Firebase verification is temporarily unavailable."""

    def unavailable(token: str) -> None:
        raise FirebaseUnavailableError(token)

    monkeypatch.setattr(api_auth, "verify_firebase_id_token", unavailable)

    response = client.get(
        "/protected",
        headers={"Authorization": "Bearer valid-token"},
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Authentication service is temporarily unavailable"}


def test_get_current_user_resolves_verified_firebase_profile(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Map verified Firebase identity and profile claims to a Memriva user."""
    expected_user = User(id=uuid7(), email="person@example.com")
    resolve_user = AsyncMock(return_value=expected_user)
    monkeypatch.setattr(api_auth, "resolve_or_create_user", resolve_user)
    session = AsyncMock(spec=AsyncSession)
    claims = api_auth.FirebaseClaims.model_validate(
        {
            "iss": "https://securetoken.google.com/memriva-dev",
            "sub": "firebase-user-id",
            "email": "person@example.com",
            "email_verified": True,
            "name": "Memriva User",
            "picture": "https://example.com/avatar.png",
        }
    )

    user = asyncio.run(api_auth.get_current_user(claims, session))

    assert user is expected_user
    resolve_user.assert_awaited_once_with(
        session,
        issuer="https://securetoken.google.com/memriva-dev",
        subject="firebase-user-id",
        email="person@example.com",
        email_verified=True,
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )


def test_get_current_user_accepts_missing_optional_profile_claims(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Resolve identities that do not expose optional name or image claims."""
    expected_user = User(id=uuid7(), email="person@example.com")
    resolve_user = AsyncMock(return_value=expected_user)
    monkeypatch.setattr(api_auth, "resolve_or_create_user", resolve_user)
    session = AsyncMock(spec=AsyncSession)
    claims = api_auth.FirebaseClaims.model_validate(
        {
            "iss": "https://securetoken.google.com/memriva-dev",
            "sub": "firebase-user-id",
            "email": "person@example.com",
            "email_verified": False,
        }
    )

    user = asyncio.run(api_auth.get_current_user(claims, session))

    assert user is expected_user
    resolve_user.assert_awaited_once_with(
        session,
        issuer="https://securetoken.google.com/memriva-dev",
        subject="firebase-user-id",
        email="person@example.com",
        email_verified=False,
        display_name=None,
        avatar_url=None,
    )
