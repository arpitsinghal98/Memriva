"""Verify Firebase Admin initialization and ID-token error translation."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from firebase_admin import App, auth
from pydantic import SecretStr

from core import auth as firebase_auth


def test_verify_firebase_id_token_uses_admin_sdk(monkeypatch: pytest.MonkeyPatch) -> None:
    """Delegate token verification and revocation options to Firebase Admin."""
    firebase_app = object()
    claims = {"sub": "firebase-user-id", "email": "user@example.com"}
    call: dict[str, object] = {}

    monkeypatch.setattr(firebase_auth, "get_firebase_app", lambda: firebase_app)

    def fake_verify_id_token(
        token: str,
        *,
        app: object,
        check_revoked: bool,
        clock_skew_seconds: int,
    ) -> dict[str, str]:
        call.update(
            token=token,
            app=app,
            check_revoked=check_revoked,
            clock_skew_seconds=clock_skew_seconds,
        )
        return claims

    monkeypatch.setattr(auth, "verify_id_token", fake_verify_id_token)

    verified_claims = firebase_auth.verify_firebase_id_token(
        "firebase-token",
        check_revoked=True,
    )

    assert verified_claims == claims
    assert call == {
        "token": "firebase-token",
        "app": firebase_app,
        "check_revoked": True,
        "clock_skew_seconds": 30,
    }


def test_verify_firebase_id_token_rejects_invalid_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Translate malformed token failures into the domain authentication error."""
    monkeypatch.setattr(firebase_auth, "get_firebase_app", object)

    def reject_token(*args: object, **kwargs: object) -> None:
        raise ValueError("bad token")

    monkeypatch.setattr(auth, "verify_id_token", reject_token)

    with pytest.raises(firebase_auth.InvalidFirebaseTokenError):
        firebase_auth.verify_firebase_id_token("bad-token")


def test_verify_firebase_id_token_reports_certificate_service_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Distinguish Firebase certificate outages from invalid user credentials."""
    monkeypatch.setattr(firebase_auth, "get_firebase_app", object)

    def fail_to_fetch_certificates(*args: object, **kwargs: object) -> None:
        cause = RuntimeError("public certificate endpoint unavailable")
        raise auth.CertificateFetchError("certificate service unavailable", cause)

    monkeypatch.setattr(auth, "verify_id_token", fail_to_fetch_certificates)

    with pytest.raises(firebase_auth.FirebaseUnavailableError):
        firebase_auth.verify_firebase_id_token("firebase-token")


def test_get_firebase_app_requires_project_id(monkeypatch: pytest.MonkeyPatch) -> None:
    """Refuse Firebase initialization without a configured project ID."""
    settings = SimpleNamespace(project_id=None)
    monkeypatch.setattr(firebase_auth, "get_firebase_settings", lambda: settings)

    with pytest.raises(RuntimeError, match="FIREBASE_PROJECT_ID is required"):
        firebase_auth.get_firebase_app()


def test_get_firebase_app_initializes_named_app(monkeypatch: pytest.MonkeyPatch) -> None:
    """Initialize a named Firebase application from environment-backed values."""
    settings = SimpleNamespace(
        project_id="memriva-test",
        client_email="firebase@example.com",
        private_key_id="private-key-id",
        private_key=SecretStr("line-one\\nline-two"),
    )
    firebase_app = Mock(spec=App)
    firebase_app.project_id = "memriva-test"
    firebase_credential = object()
    call: dict[str, object] = {}

    monkeypatch.setattr(firebase_auth, "get_firebase_settings", lambda: settings)

    def app_not_initialized(name: str) -> None:
        raise ValueError(name)

    def create_certificate(service_account_info: dict[str, str]) -> object:
        call["service_account_info"] = service_account_info
        return firebase_credential

    def initialize_app(
        credential: object,
        *,
        options: dict[str, str],
        name: str,
    ) -> object:
        call.update(credential=credential, options=options, name=name)
        return firebase_app

    monkeypatch.setattr(firebase_auth.firebase_admin, "get_app", app_not_initialized)
    monkeypatch.setattr(firebase_auth.credentials, "Certificate", create_certificate)
    monkeypatch.setattr(firebase_auth.firebase_admin, "initialize_app", initialize_app)

    assert firebase_auth.get_firebase_app() is firebase_app
    assert call == {
        "service_account_info": {
            "type": "service_account",
            "project_id": "memriva-test",
            "private_key_id": "private-key-id",
            "private_key": "line-one\nline-two",
            "client_email": "firebase@example.com",
            "token_uri": "https://oauth2.googleapis.com/token",
        },
        "credential": firebase_credential,
        "options": {"projectId": "memriva-test"},
        "name": "memriva",
    }
