"""Test FastAPI authentication dependencies."""

from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient

import auth.dependencies as dependencies_module
from auth import (
    AuthenticatedIdentity,
    InvalidAuthenticationTokenError,
    get_authenticated_identity,
)


def _protected_test_app() -> FastAPI:
    """Create a minimal app whose route requires an authenticated identity."""
    app = FastAPI()

    @app.get("/protected")
    def protected(
        identity: Annotated[
            AuthenticatedIdentity,
            Depends(get_authenticated_identity),
        ],
    ) -> dict[str, str]:
        return {"firebase_uid": identity.firebase_uid}

    return app


def test_authenticated_dependency_returns_verified_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Pass the Bearer token to verification and return its trusted identity."""
    expected_identity = AuthenticatedIdentity(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        email_verified=True,
    )
    received_token: str | None = None

    def verify_token(id_token: str) -> AuthenticatedIdentity:
        nonlocal received_token
        received_token = id_token
        return expected_identity

    monkeypatch.setattr(
        dependencies_module,
        "verify_google_id_token",
        verify_token,
    )

    with TestClient(_protected_test_app()) as client:
        response = client.get(
            "/protected",
            headers={"Authorization": "Bearer firebase-id-token"},
        )

    assert response.status_code == 200
    assert response.json() == {"firebase_uid": "firebase-user-1"}
    assert received_token == "firebase-id-token"


@pytest.mark.parametrize(
    ("authorization", "expected_detail"),
    [
        (None, "Authentication credentials are required"),
        ("Basic credentials", "Authentication credentials are required"),
    ],
)
def test_authenticated_dependency_rejects_missing_bearer_credentials(
    authorization: str | None,
    expected_detail: str,
) -> None:
    """Return a Bearer challenge when the request has no usable Bearer header."""
    headers = {} if authorization is None else {"Authorization": authorization}

    with TestClient(_protected_test_app()) as client:
        response = client.get("/protected", headers=headers)

    assert response.status_code == 401
    assert response.json() == {"detail": expected_detail}
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "credentials",
    [
        HTTPAuthorizationCredentials(scheme="Basic", credentials="credentials"),
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=""),
    ],
)
def test_authenticated_dependency_defensively_rejects_malformed_credentials(
    credentials: HTTPAuthorizationCredentials,
) -> None:
    """Reject malformed credentials even when called outside HTTPBearer."""
    with pytest.raises(
        dependencies_module.HTTPException,
        match="401: Authentication credentials are invalid",
    ):
        get_authenticated_identity(credentials)


def test_authenticated_dependency_maps_expected_authentication_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Return a generic 401 without leaking Firebase rejection details."""

    def reject_token(id_token: str) -> AuthenticatedIdentity:
        raise InvalidAuthenticationTokenError("specific Firebase failure")

    monkeypatch.setattr(
        dependencies_module,
        "verify_google_id_token",
        reject_token,
    )

    with TestClient(_protected_test_app()) as client:
        response = client.get(
            "/protected",
            headers={"Authorization": "Bearer invalid-token"},
        )

    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication credentials are invalid"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_authenticated_dependency_propagates_infrastructure_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Expose infrastructure failures instead of reporting bad user credentials."""

    def fail_verification(id_token: str) -> AuthenticatedIdentity:
        raise RuntimeError("Firebase unavailable")

    monkeypatch.setattr(
        dependencies_module,
        "verify_google_id_token",
        fail_verification,
    )
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="firebase-id-token",
    )

    with pytest.raises(RuntimeError, match="Firebase unavailable"):
        get_authenticated_identity(credentials)
