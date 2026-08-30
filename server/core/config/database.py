from functools import lru_cache

from pydantic import Field, field_validator

from core.config.base import EnvSettings


class DatabaseSettings(EnvSettings):
    """Neon runtime and migration connection settings."""

    url: str | None = Field(default=None, validation_alias="DATABASE_URL")
    migration_url: str | None = Field(
        default=None,
        validation_alias="DATABASE_MIGRATION_URL",
    )

    @field_validator("url", "migration_url", mode="before")
    @classmethod
    def use_psycopg_driver(cls, value: object) -> object:
        if not isinstance(value, str):
            return value

        for prefix in ("postgresql://", "postgres://"):
            if value.startswith(prefix):
                return f"postgresql+psycopg://{value.removeprefix(prefix)}"

        return value


@lru_cache
def get_database_settings() -> DatabaseSettings:
    return DatabaseSettings()
