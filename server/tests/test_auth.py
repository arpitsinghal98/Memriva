"""Test Firebase authentication at the backend trust boundary."""

from collections.abc import Iterator
from typing import Never
from uuid import uuid4

import firebase_admin
import pytest
from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from firebase_admin import App
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials as firebase_credentials

import auth as auth_module
from auth import FirebasePrincipal, get_authenticated_user


@pytest.fixture
def firebase_app() -> Iterator[App]:
    """Provide an isolated Firebase application without contacting Google."""
    app = firebase_admin.initialize_app(
        firebase_credentials.ApplicationDefault(),
        name=f"auth-test-{uuid4()}",
    )
    if not isinstance(app, App):
        raise TypeError("Firebase Admin returned an unexpected application type.")

    try:
        yield app
    finally:
        firebase_admin.delete_app(app)


def _authorization(token: str) -> HTTPAuthorizationCredentials:
    """Create a Bearer authorization value for a dependency test."""
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def _use_firebase_app(monkeypatch: pytest.MonkeyPatch, app: App) -> None:
    """Replace production Firebase initialization with the isolated test app."""

    def get_test_firebase_app() -> App:
        return app

    monkeypatch.setattr(auth_module, "get_firebase_app", get_test_firebase_app)


def _assert_unauthorized(error: HTTPException) -> None:
    """Confirm that an authentication failure uses the standard response."""
    assert error.status_code == status.HTTP_401_UNAUTHORIZED
    assert error.headers == {"WWW-Authenticate": "Bearer"}


def test_missing_token_is_rejected() -> None:
    """Reject requests that do not provide Bearer credentials."""
    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(None)

    _assert_unauthorized(captured.value)


def test_invalid_token_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject tokens that Firebase identifies as invalid."""
    _use_firebase_app(monkeypatch, firebase_app)

    def reject_token(token: str, *, app: App) -> Never:
        assert token == "invalid-token"
        assert app is firebase_app
        raise firebase_auth.InvalidIdTokenError("Token is invalid.")

    monkeypatch.setattr(firebase_auth, "verify_id_token", reject_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("invalid-token"))

    _assert_unauthorized(captured.value)


def test_expired_token_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject tokens that Firebase identifies as expired."""
    _use_firebase_app(monkeypatch, firebase_app)

    def reject_token(token: str, *, app: App) -> Never:
        assert token == "expired-token"
        assert app is firebase_app
        raise firebase_auth.ExpiredIdTokenError("Token has expired.", cause=None)

    monkeypatch.setattr(firebase_auth, "verify_id_token", reject_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("expired-token"))

    _assert_unauthorized(captured.value)


def test_non_string_uid_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject verified claim data that does not satisfy our typed boundary."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "malformed-claims-token"
        assert app is firebase_app
        return {
            "uid": 123,
            "email": "person@example.com",
            "email_verified": True,
        }

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("malformed-claims-token"))

    _assert_unauthorized(captured.value)


def test_missing_email_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject verified claims that do not contain the required email."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "missing-email-token"
        assert app is firebase_app
        return {"uid": "firebase-user-123", "email_verified": True}

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("missing-email-token"))

    _assert_unauthorized(captured.value)


def test_invalid_email_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject verified claims whose email is not structurally valid."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "invalid-email-token"
        assert app is firebase_app
        return {
            "uid": "firebase-user-123",
            "email": "not-an-email",
            "email_verified": True,
        }

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("invalid-email-token"))

    _assert_unauthorized(captured.value)


def test_missing_email_verification_claim_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject verified claims that omit the required verification state."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "missing-email-verification-token"
        assert app is firebase_app
        return {
            "uid": "firebase-user-123",
            "email": "person@example.com",
        }

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("missing-email-verification-token"))

    _assert_unauthorized(captured.value)


def test_non_boolean_email_verification_claim_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Reject a verification claim that is not a strict boolean."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "malformed-email-verification-token"
        assert app is firebase_app
        return {
            "uid": "firebase-user-123",
            "email": "person@example.com",
            "email_verified": "true",
        }

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("malformed-email-verification-token"))

    _assert_unauthorized(captured.value)


def test_unverified_email_is_forbidden(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Forbid a valid Firebase identity whose email is not verified."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "unverified-email-token"
        assert app is firebase_app
        return {
            "uid": "firebase-user-123",
            "email": "person@example.com",
            "email_verified": False,
        }

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    with pytest.raises(HTTPException) as captured:
        get_authenticated_user(_authorization("unverified-email-token"))

    assert captured.value.status_code == status.HTTP_403_FORBIDDEN
    assert captured.value.detail == "Email verification is required."
    assert captured.value.headers is None


def test_valid_token_returns_typed_principal(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Return a typed principal for a token successfully verified by Firebase."""
    _use_firebase_app(monkeypatch, firebase_app)

    def verify_token(token: str, *, app: App) -> dict[str, object]:
        assert token == "valid-token"
        assert app is firebase_app
        return {
            "uid": "firebase-user-123",
            "email": "person@example.com",
            "email_verified": True,
        }

    monkeypatch.setattr(firebase_auth, "verify_id_token", verify_token)

    principal = get_authenticated_user(_authorization("valid-token"))

    assert principal == FirebasePrincipal(
        uid="firebase-user-123",
        email="person@example.com",
    )
