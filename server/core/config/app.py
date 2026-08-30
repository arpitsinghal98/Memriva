from functools import lru_cache

from pydantic import Field

from core.config.base import EnvSettings


class AppSettings(EnvSettings):
    """General FastAPI application settings."""

    name: str = Field(default="Memriva API", validation_alias="APP_NAME")
    version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    debug: bool = Field(default=False, validation_alias="DEBUG")


@lru_cache
def get_app_settings() -> AppSettings:
    return AppSettings()
