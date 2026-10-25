"""Test initialization of the Firebase Admin application."""

from collections.abc import Mapping

import pytest
from pydantic import SecretStr

import auth.firebase as firebase_module
from auth.firebase import get_firebase_app
from config import Settings


def test_get_firebase_app_builds_service_account_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Normalize credentials, initialize Firebase, and cache the resulting app."""
    settings = Settings.model_construct(
        firebase_project_id="memriva-test",
        firebase_client_email="firebase-admin@example.iam.gserviceaccount.com",
        firebase_private_key=SecretStr("first-line\\nsecond-line\\n"),
    )
    expected_credential = object()
    expected_app = object()
    received_certificate: Mapping[str, str] | None = None
    received_options: Mapping[str, str] | None = None

    def create_certificate(certificate: Mapping[str, str]) -> object:
        nonlocal received_certificate
        received_certificate = certificate
        return expected_credential

    def initialize_app(
        credential: object,
        options: Mapping[str, str],
    ) -> object:
        nonlocal received_options
        assert credential is expected_credential
        received_options = options
        return expected_app

    monkeypatch.setattr(firebase_module, "get_settings", lambda: settings)
    monkeypatch.setattr(
        firebase_module.credentials,
        "Certificate",
        create_certificate,
    )
    monkeypatch.setattr(
        firebase_module.firebase_admin, "initialize_app", initialize_app
    )
    get_firebase_app.cache_clear()

    try:
        app = get_firebase_app()

        assert app is expected_app
        assert get_firebase_app() is app
        assert received_certificate == {
            "type": "service_account",
            "project_id": "memriva-test",
            "client_email": "firebase-admin@example.iam.gserviceaccount.com",
            "private_key": "first-line\nsecond-line\n",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
        assert received_options == {"projectId": "memriva-test"}
    finally:
        get_firebase_app.cache_clear()


def test_get_firebase_app_propagates_invalid_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fail loudly when Firebase rejects configured service-account credentials."""
    settings = Settings.model_construct(
        firebase_project_id="memriva-test",
        firebase_client_email="firebase-admin@example.iam.gserviceaccount.com",
        firebase_private_key=SecretStr("invalid-private-key"),
    )

    def reject_certificate(certificate: Mapping[str, str]) -> object:
        raise ValueError("invalid Firebase credentials")

    monkeypatch.setattr(firebase_module, "get_settings", lambda: settings)
    monkeypatch.setattr(
        firebase_module.credentials,
        "Certificate",
        reject_certificate,
    )
    get_firebase_app.cache_clear()

    try:
        with pytest.raises(ValueError, match="invalid Firebase credentials"):
            get_firebase_app()
    finally:
        get_firebase_app.cache_clear()
