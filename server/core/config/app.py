"""Define general FastAPI application settings."""

from functools import lru_cache

from pydantic import Field

from core.config.base import EnvSettings


class AppSettings(EnvSettings):
    """Control application identity and runtime behavior.

    Attributes:
        name: Human-readable API name exposed in OpenAPI documentation.
        version: API release version exposed in OpenAPI documentation.
        environment: Deployment label such as ``development`` or ``production``.
        debug: Whether FastAPI should expose development debugging behavior.
    """

    name: str = Field(default="Memriva API", validation_alias="APP_NAME")
    version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    debug: bool = Field(default=False, validation_alias="DEBUG")


@lru_cache
def get_app_settings() -> AppSettings:
    """Return process-cached application settings.

    Returns:
        The validated application settings loaded on first use.
    """
    return AppSettings()
