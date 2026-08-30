from pydantic import SecretStr

from core.config import Settings


def test_neon_database_urls_use_async_psycopg_driver() -> None:
    settings = Settings(
        database_url="postgresql://user:password@pooler.example.com/database",
        database_migration_url="postgresql://user:password@direct.example.com/database",
        _env_file=None,
    )

    assert settings.database_url is not None
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.database_migration_url is not None
    assert settings.database_migration_url.startswith("postgresql+psycopg://")


def test_explicit_database_driver_is_preserved() -> None:
    database_url = "postgresql+psycopg://user:password@example.com/database"

    settings = Settings(database_url=database_url, _env_file=None)

    assert settings.database_url == database_url


def test_firebase_private_key_is_stored_as_a_secret() -> None:
    private_key = "private-key-value"

    settings = Settings(firebase_private_key=private_key, _env_file=None)

    assert isinstance(settings.firebase_private_key, SecretStr)
    assert settings.firebase_private_key.get_secret_value() == private_key
    assert private_key not in repr(settings)
