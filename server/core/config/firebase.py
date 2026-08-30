"""Define Firebase project and service-account settings."""

from functools import lru_cache

from pydantic import Field, SecretStr

from core.config.base import EnvSettings


class FirebaseSettings(EnvSettings):
    """Store the credentials required by the Firebase Admin SDK.

    Attributes:
        project_id: Firebase project that issues Memriva client ID tokens.
        client_email: Service-account email used to authenticate the Admin SDK.
        private_key_id: Optional identifier for the active service-account key.
        private_key: Service-account private key protected from normal string
            representation by Pydantic's ``SecretStr`` type.
    """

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
    """Return process-cached Firebase settings.

    Returns:
        The validated Firebase settings loaded on first use.
    """
    return FirebaseSettings()
