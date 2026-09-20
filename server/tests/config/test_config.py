"""Test loading and caching of server configuration."""

import pytest
from pydantic import ValidationError

from config import Settings, get_settings


def test_get_settings_loads_required_environment_and_is_cached(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Load typed settings once and reuse the same immutable configuration source."""
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://user:password@example.com/memriva",
    )
    monkeypatch.setenv("FIREBASE_PROJECT_ID", "memriva-test")
    monkeypatch.setenv(
        "FIREBASE_CLIENT_EMAIL",
        "firebase-admin@example.iam.gserviceaccount.com",
    )
    monkeypatch.setenv("FIREBASE_PRIVATE_KEY", "test-private-key")
    monkeypatch.setenv("TRANSCRIPTION_PROVIDER", "openrouter")
    monkeypatch.setenv("TRANSCRIPTION_MODEL_ID", "qwen/qwen3-asr-1.7b")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-openrouter-key")
    get_settings.cache_clear()

    try:
        settings = get_settings()

        assert settings.database_url.endswith("/memriva")
        assert settings.firebase_project_id == "memriva-test"
        assert (
            settings.firebase_client_email
            == "firebase-admin@example.iam.gserviceaccount.com"
        )
        assert settings.firebase_private_key.get_secret_value() == "test-private-key"
        assert settings.transcription_provider == "openrouter"
        assert settings.transcription_model_id == "qwen/qwen3-asr-1.7b"
        assert settings.openrouter_api_key is not None
        assert settings.openrouter_api_key.get_secret_value() == "test-openrouter-key"
        assert get_settings() is settings
    finally:
        get_settings.cache_clear()


def test_settings_reject_unsupported_transcription_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reject providers that do not have a supported backend adapter."""
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://user:password@example.com/memriva",
    )
    monkeypatch.setenv("FIREBASE_PROJECT_ID", "memriva-test")
    monkeypatch.setenv(
        "FIREBASE_CLIENT_EMAIL",
        "firebase-admin@example.iam.gserviceaccount.com",
    )
    monkeypatch.setenv("FIREBASE_PRIVATE_KEY", "test-private-key")
    monkeypatch.setenv("TRANSCRIPTION_PROVIDER", "unsupported")
    monkeypatch.setenv("TRANSCRIPTION_MODEL_ID", "example/model")

    with pytest.raises(ValidationError, match="TRANSCRIPTION_PROVIDER"):
        Settings()
