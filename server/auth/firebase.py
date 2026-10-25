"""Initialize and expose the Firebase Admin application."""

from functools import lru_cache

import firebase_admin
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials
from pydantic import BaseModel, ConfigDict, EmailStr, HttpUrl, ValidationError

from auth.identity import AuthenticatedIdentity
from config import get_settings


class AuthenticationError(ValueError):
    """Represent an expected authentication rejection."""


class InvalidAuthenticationTokenError(AuthenticationError):
    """Report a token that Firebase or claim validation cannot trust."""


class UnsupportedAuthenticationProviderError(AuthenticationError):
    """Report a valid Firebase token created by a non-Google provider."""


class UnverifiedAuthenticationEmailError(AuthenticationError):
    """Report a Google identity whose email has not been verified."""


class _FirebaseMetadata(BaseModel):
    """Validate the Firebase-specific section of an ID token."""

    model_config = ConfigDict(extra="ignore", strict=True)

    sign_in_provider: str


class _FirebaseClaims(BaseModel):
    """Validate claims required to build a trusted backend identity."""

    model_config = ConfigDict(extra="ignore", strict=True)

    sub: str
    email: EmailStr
    email_verified: bool
    name: str | None = None
    picture: HttpUrl | None = None
    firebase: _FirebaseMetadata


@lru_cache(maxsize=1)
def get_firebase_app() -> firebase_admin.App:
    """Initialize Firebase Admin once with the configured service account."""
    settings = get_settings()
    credential = credentials.Certificate(
        {
            "type": "service_account",
            "project_id": settings.firebase_project_id,
            "client_email": settings.firebase_client_email,
            "private_key": settings.firebase_private_key.get_secret_value().replace(
                "\\n",
                "\n",
            ),
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    )
    return firebase_admin.initialize_app(
        credential,
        {"projectId": settings.firebase_project_id},
    )


def verify_google_id_token(id_token: str) -> AuthenticatedIdentity:
    """Verify a Firebase ID token and accept only verified Google identities."""
    app = get_firebase_app()

    try:
        decoded_token = firebase_auth.verify_id_token(
            id_token,
            app=app,
            check_revoked=False,
        )
    except (
        ValueError,
        firebase_auth.ExpiredIdTokenError,
        firebase_auth.InvalidIdTokenError,
        firebase_auth.RevokedIdTokenError,
        firebase_auth.UserDisabledError,
    ) as error:
        raise InvalidAuthenticationTokenError("Invalid Firebase ID token") from error

    try:
        claims = _FirebaseClaims.model_validate(decoded_token)
    except ValidationError as error:
        raise InvalidAuthenticationTokenError(
            "Firebase ID token is missing required claims"
        ) from error

    if claims.firebase.sign_in_provider != "google.com":
        raise UnsupportedAuthenticationProviderError(
            "Only Google authentication is supported"
        )

    if not claims.email_verified:
        raise UnverifiedAuthenticationEmailError(
            "Google account email must be verified"
        )

    return AuthenticatedIdentity(
        firebase_uid=claims.sub,
        email=claims.email,
        email_verified=True,
        display_name=claims.name,
        avatar_url=claims.picture,
    )
