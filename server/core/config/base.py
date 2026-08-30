"""Define the shared environment-file behavior for all settings groups."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class EnvSettings(BaseSettings):
    """Load settings from process variables with a local ``.env`` fallback.

    Process environment variables take precedence over the ``server/.env`` file.
    Unknown variables are ignored so each settings class can read only the values
    it owns without requiring one oversized central configuration model.
    """

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )
