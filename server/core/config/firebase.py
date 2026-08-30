from functools import lru_cache

from pydantic import Field, SecretStr

from core.config.base import EnvSettings


class FirebaseSettings(EnvSettings):
    """Firebase project and service-account settings."""

    project_id: str | None = Field(default=None, validation_alias="FIREBASE_PROJECT_ID")
    client_email: str | None = Field(default=None, validation_alias="FIREBASE_CLIENT_EMAIL")
    private_key_id: str | None = Field(
        default=None,
        validation_alias="FIREBASE_PRIVATE_KEY_ID",
    )
    private_key: SecretStr | None = Field(
        default=None,
        validation_alias="FIREBASE_PRIVATE_KEY",
    )


@lru_cache
def get_firebase_settings() -> FirebaseSettings:
    return FirebaseSettings()
