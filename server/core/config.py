from functools import lru_cache

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Memriva API"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    firebase_project_id: str | None = None
    firebase_client_email: str | None = None
    firebase_private_key_id: str | None = None
    firebase_private_key: SecretStr | None = None
    database_url: str | None = None
    database_migration_url: str | None = None

    @field_validator("database_url", "database_migration_url", mode="before")
    @classmethod
    def use_psycopg_driver(cls, value: object) -> object:
        if not isinstance(value, str):
            return value

        for prefix in ("postgresql://", "postgres://"):
            if value.startswith(prefix):
                return f"postgresql+psycopg://{value.removeprefix(prefix)}"

        return value

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
