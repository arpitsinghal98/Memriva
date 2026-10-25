"""Load and validate backend configuration from environment variables."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Store configuration required by the Memriva backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        frozen=True,
    )

    firebase_project_id: str = Field(validation_alias="FIREBASE_PROJECT_ID")
    firebase_client_email: str = Field(validation_alias="FIREBASE_CLIENT_EMAIL")
    firebase_private_key: SecretStr = Field(validation_alias="FIREBASE_PRIVATE_KEY")
    database_url: SecretStr = Field(validation_alias="DATABASE_URL")
    database_migration_url: SecretStr = Field(validation_alias="DATABASE_MIGRATION_URL")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once and reuse them for the process lifetime."""
    return Settings()
