"""Verify HTTP bearer-token handling at the FastAPI dependency boundary."""

from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from api import auth as api_auth
from core.auth import FirebaseUnavailableError, InvalidFirebaseTokenError

app = FastAPI()


@app.get("/protected")
def protected_endpoint(
    current_user: Annotated[api_auth.FirebaseClaims, Depends(api_auth.get_firebase_claims)],
) -> dict[str, str]:
    """Expose a minimal protected endpoint used only by authentication tests."""
    return {"uid": str(current_user["sub"])}


client = TestClient(app)


def test_missing_bearer_token_is_unauthorized() -> None:
    """Reject a protected request that omits bearer credentials."""
    response = client.get("/protected")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_valid_bearer_token_returns_current_user(monkeypatch: pytest.MonkeyPatch) -> None:
    """Return verified identity claims for a valid bearer token."""

    def verify_token(token: str) -> dict[str, str]:
        assert token == "valid-token"
        return {"sub": "firebase-user-id"}

    monkeypatch.setattr(api_auth, "verify_firebase_id_token", verify_token)

    response = client.get(
        "/protected",
        headers={"Authorization": "Bearer valid-token"},
    )

    assert response.status_code == 200
    assert response.json() == {"uid": "firebase-user-id"}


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
