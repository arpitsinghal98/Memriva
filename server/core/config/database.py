"""Define Neon runtime and migration database connection settings."""

from functools import lru_cache

from pydantic import Field, field_validator

from core.config.base import EnvSettings


class DatabaseSettings(EnvSettings):
    """Store separate Neon URLs for application traffic and schema migrations.

    Attributes:
        url: Pooled Neon URL used by API and worker database sessions.
        migration_url: Direct Neon URL used by Alembic because migrations require
            a stable session and can use PostgreSQL features unsupported by a
            transaction pooler.
    """

    url: str | None = Field(default=None, validation_alias="DATABASE_URL")
    migration_url: str | None = Field(
        default=None,
        validation_alias="DATABASE_MIGRATION_URL",
    )

    @field_validator("url", "migration_url", mode="before")
    @classmethod
    def use_psycopg_driver(cls, value: object) -> object:
        """Normalize common PostgreSQL URLs for SQLAlchemy's Psycopg driver.

        Neon commonly provides URLs beginning with ``postgresql://`` while the
        asynchronous SQLAlchemy engine needs ``postgresql+psycopg://``. Explicit
        driver URLs are preserved unchanged.

        Args:
            value: Raw setting value supplied by Pydantic's settings loader.

        Returns:
            A normalized URL string, or the original non-string value so Pydantic
            can perform its normal validation.
        """
        if not isinstance(value, str):
            return value

        for prefix in ("postgresql://", "postgres://"):
            if value.startswith(prefix):
                return f"postgresql+psycopg://{value.removeprefix(prefix)}"

        return value


@lru_cache
def get_database_settings() -> DatabaseSettings:
    """Return process-cached database settings.

    Returns:
        The validated database settings loaded on first use.
    """
    return DatabaseSettings()
