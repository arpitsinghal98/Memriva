"""Test loading and caching of server configuration."""

import pytest

from config import get_settings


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
        assert get_settings() is settings
    finally:
        get_settings.cache_clear()
