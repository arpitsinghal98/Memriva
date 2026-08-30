"""Verify typed configuration loading and normalization rules."""

from pydantic import SecretStr

from core.config import DatabaseSettings, FirebaseSettings


def test_neon_database_urls_use_async_psycopg_driver() -> None:
    """Add the async Psycopg driver to pooled and direct Neon URLs."""
    settings = DatabaseSettings(
        url="postgresql://user:password@pooler.example.com/database",
        migration_url="postgresql://user:password@direct.example.com/database",
        _env_file=None,
    )

    assert settings.url is not None
    assert settings.url.startswith("postgresql+psycopg://")
    assert settings.migration_url is not None
    assert settings.migration_url.startswith("postgresql+psycopg://")


def test_explicit_database_driver_is_preserved() -> None:
    """Preserve database URLs that already declare a SQLAlchemy driver."""
    database_url = "postgresql+psycopg://user:password@example.com/database"

    settings = DatabaseSettings(url=database_url, _env_file=None)

    assert settings.url == database_url


def test_firebase_private_key_is_stored_as_a_secret() -> None:
    """Prevent Firebase private-key contents from appearing in representations."""
    private_key = "private-key-value"

    settings = FirebaseSettings(private_key=private_key, _env_file=None)

    assert isinstance(settings.private_key, SecretStr)
    assert settings.private_key.get_secret_value() == private_key
    assert private_key not in repr(settings)
