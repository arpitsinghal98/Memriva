"""Test verification of Firebase ID tokens for Google authentication."""

from collections.abc import Mapping

import pytest

import auth.firebase as firebase_module
from auth import (
    InvalidAuthenticationTokenError,
    UnsupportedAuthenticationProviderError,
    UnverifiedAuthenticationEmailError,
    verify_google_id_token,
)


def _google_claims() -> dict[str, object]:
    """Return valid Firebase claims for a Google-authenticated user."""
    return {
        "sub": "firebase-user-1",
        "email": "user@example.com",
        "email_verified": True,
        "name": "Memriva User",
        "picture": "https://example.com/avatar.png",
        "firebase": {"sign_in_provider": "google.com"},
    }


def test_verify_google_id_token_returns_trusted_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify through Firebase and translate trusted claims into an identity."""
    expected_app = object()
    received_token: str | None = None

    def verify_token(
        id_token: str,
        *,
        app: object,
        check_revoked: bool,
    ) -> Mapping[str, object]:
        nonlocal received_token
        assert app is expected_app
        assert check_revoked is False
        received_token = id_token
        return _google_claims()

    monkeypatch.setattr(firebase_module, "get_firebase_app", lambda: expected_app)
    monkeypatch.setattr(firebase_module.firebase_auth, "verify_id_token", verify_token)

    identity = verify_google_id_token("firebase-id-token")

    assert received_token == "firebase-id-token"
    assert identity.firebase_uid == "firebase-user-1"
    assert identity.email == "user@example.com"
    assert identity.email_verified is True
    assert identity.display_name == "Memriva User"
    assert str(identity.avatar_url) == "https://example.com/avatar.png"


def test_verify_google_id_token_allows_optional_profile_claims_to_be_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Authenticate without optional Google display-name and avatar claims."""
    claims = _google_claims()
    del claims["name"]
    del claims["picture"]

    monkeypatch.setattr(firebase_module, "get_firebase_app", object)
    monkeypatch.setattr(
        firebase_module.firebase_auth,
        "verify_id_token",
        lambda id_token, *, app, check_revoked: claims,
    )

    identity = verify_google_id_token("firebase-id-token")

    assert identity.display_name is None
    assert identity.avatar_url is None


def test_verify_google_id_token_rejects_firebase_token_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Translate expected Firebase rejection into the authentication boundary error."""

    def reject_token(id_token: str, *, app: object, check_revoked: bool) -> None:
        raise firebase_module.firebase_auth.InvalidIdTokenError("invalid token")

    monkeypatch.setattr(firebase_module, "get_firebase_app", object)
    monkeypatch.setattr(
        firebase_module.firebase_auth,
        "verify_id_token",
        reject_token,
    )

    with pytest.raises(
        InvalidAuthenticationTokenError,
        match="Invalid Firebase ID token",
    ):
        verify_google_id_token("invalid-token")


def test_verify_google_id_token_rejects_missing_required_claims(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reject Firebase output that cannot form a trusted identity."""
    claims = _google_claims()
    del claims["email"]

    monkeypatch.setattr(firebase_module, "get_firebase_app", object)
    monkeypatch.setattr(
        firebase_module.firebase_auth,
        "verify_id_token",
        lambda id_token, *, app, check_revoked: claims,
    )

    with pytest.raises(
        InvalidAuthenticationTokenError,
        match="Firebase ID token is missing required claims",
    ):
        verify_google_id_token("firebase-id-token")


def test_verify_google_id_token_rejects_non_google_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reject otherwise valid Firebase identities created by another provider."""
    claims = _google_claims()
    claims["firebase"] = {"sign_in_provider": "password"}

    monkeypatch.setattr(firebase_module, "get_firebase_app", object)
    monkeypatch.setattr(
        firebase_module.firebase_auth,
        "verify_id_token",
        lambda id_token, *, app, check_revoked: claims,
    )

    with pytest.raises(
        UnsupportedAuthenticationProviderError,
        match="Only Google authentication is supported",
    ):
        verify_google_id_token("firebase-id-token")


def test_verify_google_id_token_rejects_unverified_email(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reject Google identities whose email claim is not verified."""
    claims = _google_claims()
    claims["email_verified"] = False

    monkeypatch.setattr(firebase_module, "get_firebase_app", object)
    monkeypatch.setattr(
        firebase_module.firebase_auth,
        "verify_id_token",
        lambda id_token, *, app, check_revoked: claims,
    )

    with pytest.raises(
        UnverifiedAuthenticationEmailError,
        match="Google account email must be verified",
    ):
        verify_google_id_token("firebase-id-token")


def test_verify_google_id_token_propagates_firebase_initialization_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Expose Firebase infrastructure failures instead of reporting a bad user token."""

    def fail_initialization() -> object:
        raise RuntimeError("Firebase unavailable")

    monkeypatch.setattr(firebase_module, "get_firebase_app", fail_initialization)

    with pytest.raises(RuntimeError, match="Firebase unavailable"):
        verify_google_id_token("firebase-id-token")
