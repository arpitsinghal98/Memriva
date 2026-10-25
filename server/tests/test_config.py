"""Test loading and validation of backend configuration."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from config import Settings, get_settings

_REQUIRED_ENVIRONMENT_VARIABLES = (
    "FIREBASE_PROJECT_ID",
    "FIREBASE_CLIENT_EMAIL",
    "FIREBASE_PRIVATE_KEY",
    "DATABASE_URL",
    "DATABASE_MIGRATION_URL",
)


def test_get_settings_loads_typed_values_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Load required Firebase values and cache the immutable settings object."""
    monkeypatch.setenv("FIREBASE_PROJECT_ID", "memriva-test")
    monkeypatch.setenv(
        "FIREBASE_CLIENT_EMAIL",
        "firebase-admin@example.iam.gserviceaccount.com",
    )
    monkeypatch.setenv("FIREBASE_PRIVATE_KEY", "test-private-key")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://user:password@pooler.example.com/memriva",
    )
    monkeypatch.setenv(
        "DATABASE_MIGRATION_URL",
        "postgresql+psycopg://user:password@direct.example.com/memriva",
    )
    get_settings.cache_clear()

    try:
        settings = get_settings()

        assert settings.firebase_project_id == "memriva-test"
        assert (
            settings.firebase_client_email
            == "firebase-admin@example.iam.gserviceaccount.com"
        )
        assert settings.firebase_private_key.get_secret_value() == "test-private-key"
        assert str(settings.firebase_private_key) == "**********"
        assert (
            settings.database_url.get_secret_value()
            == "postgresql+psycopg://user:password@pooler.example.com/memriva"
        )
        assert (
            settings.database_migration_url.get_secret_value()
            == "postgresql+psycopg://user:password@direct.example.com/memriva"
        )
        assert str(settings.database_url) == "**********"
        assert str(settings.database_migration_url) == "**********"
        assert get_settings() is settings
    finally:
        get_settings.cache_clear()


def test_settings_reject_missing_required_configuration(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Fail validation when required backend configuration is unavailable."""
    monkeypatch.chdir(tmp_path)
    for variable_name in _REQUIRED_ENVIRONMENT_VARIABLES:
        monkeypatch.delenv(variable_name, raising=False)

    with pytest.raises(ValidationError) as error:
        Settings()

    message = str(error.value)
    assert "FIREBASE_PROJECT_ID" in message
    assert "FIREBASE_CLIENT_EMAIL" in message
    assert "FIREBASE_PRIVATE_KEY" in message
    assert "DATABASE_URL" in message
    assert "DATABASE_MIGRATION_URL" in message
