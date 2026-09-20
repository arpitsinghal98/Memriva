"""Load and validate backend configuration from environment variables."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from transcription import TranscriptionProviderName


class Settings(BaseSettings):
    """Configuration required by the Memriva backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(validation_alias="DATABASE_URL")
    firebase_project_id: str = Field(validation_alias="FIREBASE_PROJECT_ID")
    firebase_client_email: str = Field(validation_alias="FIREBASE_CLIENT_EMAIL")
    firebase_private_key: SecretStr = Field(validation_alias="FIREBASE_PRIVATE_KEY")
    transcription_provider: TranscriptionProviderName = Field(
        validation_alias="TRANSCRIPTION_PROVIDER"
    )
    transcription_model_id: str = Field(validation_alias="TRANSCRIPTION_MODEL_ID")
    openrouter_api_key: SecretStr | None = Field(
        default=None,
        validation_alias="OPENROUTER_API_KEY",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load the settings once and reuse them throughout the process."""
    return Settings()
