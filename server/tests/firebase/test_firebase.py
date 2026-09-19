"""Test construction and caching of the Firebase Admin application."""

from collections.abc import Iterator
from uuid import uuid4

import firebase_admin
import pytest
from firebase_admin import App
from firebase_admin import credentials as firebase_credentials
from firebase_admin.credentials import Base as FirebaseCredential

import firebase as firebase_module
from config import Settings


@pytest.fixture
def firebase_app() -> Iterator[App]:
    """Provide an isolated Firebase application for initialization tests."""
    app = firebase_admin.initialize_app(
        firebase_credentials.ApplicationDefault(),
        name=f"firebase-test-{uuid4()}",
    )
    if not isinstance(app, App):
        raise TypeError("Firebase Admin returned an unexpected application type.")

    try:
        yield app
    finally:
        firebase_admin.delete_app(app)


def _settings() -> Settings:
    """Build valid typed settings without reading the developer's environment."""
    return Settings.model_validate(
        {
            "DATABASE_URL": "postgresql+psycopg://user:password@example.com/memriva",
            "FIREBASE_PROJECT_ID": "memriva-test",
            "FIREBASE_CLIENT_EMAIL": ("firebase-admin@example.iam.gserviceaccount.com"),
            "FIREBASE_PRIVATE_KEY": "test-private-key",
        }
    )


def test_get_firebase_app_initializes_once(
    monkeypatch: pytest.MonkeyPatch,
    firebase_app: App,
) -> None:
    """Build the expected credential and cache one Firebase application."""
    credential = firebase_credentials.ApplicationDefault()
    initialization_count = 0

    def create_credential(values: dict[str, str]) -> FirebaseCredential:
        assert values == {
            "type": "service_account",
            "project_id": "memriva-test",
            "client_email": "firebase-admin@example.iam.gserviceaccount.com",
            "private_key": "test-private-key",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
        return credential

    def initialize(received_credential: FirebaseCredential) -> App:
        nonlocal initialization_count
        assert received_credential is credential
        initialization_count += 1
        return firebase_app

    monkeypatch.setattr(firebase_module, "get_settings", _settings)
    monkeypatch.setattr(firebase_module.credentials, "Certificate", create_credential)
    monkeypatch.setattr(firebase_module.firebase_admin, "initialize_app", initialize)
    firebase_module.get_firebase_app.cache_clear()

    try:
        assert firebase_module.get_firebase_app() is firebase_app
        assert firebase_module.get_firebase_app() is firebase_app
        assert initialization_count == 1
    finally:
        firebase_module.get_firebase_app.cache_clear()


def test_get_firebase_app_rejects_unexpected_sdk_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fail loudly if Firebase Admin violates its documented return contract."""
    credential = firebase_credentials.ApplicationDefault()

    def create_credential(values: dict[str, str]) -> FirebaseCredential:
        assert values["project_id"] == "memriva-test"
        return credential

    def initialize(received_credential: FirebaseCredential) -> object:
        assert received_credential is credential
        return object()

    monkeypatch.setattr(firebase_module, "get_settings", _settings)
    monkeypatch.setattr(firebase_module.credentials, "Certificate", create_credential)
    monkeypatch.setattr(firebase_module.firebase_admin, "initialize_app", initialize)
    firebase_module.get_firebase_app.cache_clear()

    try:
        with pytest.raises(
            TypeError,
            match="Firebase Admin returned an unexpected application type",
        ):
            firebase_module.get_firebase_app()
    finally:
        firebase_module.get_firebase_app.cache_clear()
