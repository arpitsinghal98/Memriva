"""Initialize Firebase Admin and verify client-issued Firebase ID tokens."""

from collections.abc import Mapping
from typing import Any

import firebase_admin
from firebase_admin import App, auth, credentials

from core.config import FirebaseSettings, get_firebase_settings

_CLOCK_SKEW_SECONDS = 30
_FIREBASE_APP_NAME = "memriva"


class InvalidFirebaseTokenError(Exception):
    """Raised when a Firebase ID token cannot be trusted."""


class FirebaseUnavailableError(Exception):
    """Raised when Firebase cannot verify tokens temporarily."""


def _create_firebase_credential(settings: FirebaseSettings) -> credentials.Certificate:
    """Build a Firebase certificate from environment-backed settings.

    Private key newlines are commonly escaped inside environment variables. They
    are restored before the service-account mapping is passed to Firebase's
    supported ``Certificate`` constructor.

    Args:
        settings: Validated Firebase project and service-account configuration.

    Returns:
        A Firebase Admin certificate suitable for application initialization.

    Raises:
        RuntimeError: If the project ID, client email, or private key is missing.
    """
    project_id = settings.project_id
    if not project_id:
        raise RuntimeError("FIREBASE_PROJECT_ID is required")

    client_email = settings.client_email
    if not client_email:
        raise RuntimeError("FIREBASE_CLIENT_EMAIL is required")

    private_key_secret = settings.private_key
    if private_key_secret is None:
        raise RuntimeError("FIREBASE_PRIVATE_KEY is required")

    private_key = private_key_secret.get_secret_value()
    if not private_key:
        raise RuntimeError("FIREBASE_PRIVATE_KEY is required")

    service_account_info = {
        "type": "service_account",
        "project_id": project_id,
        "private_key": private_key.replace("\\n", "\n"),
        "client_email": client_email,
        "token_uri": "https://oauth2.googleapis.com/token",
    }
    if settings.private_key_id:
        service_account_info["private_key_id"] = settings.private_key_id

    return credentials.Certificate(service_account_info)


def get_firebase_app() -> App:
    """Return the process-wide Firebase Admin application.

    The named application avoids collisions with other Firebase applications in
    the same Python process. A cached Firebase application is accepted only when
    it belongs to the currently configured project.

    Returns:
        The initialized Firebase Admin application for Memriva.

    Raises:
        RuntimeError: If configuration is incomplete or an existing named app is
            connected to a different Firebase project.
    """
    settings = get_firebase_settings()
    project_id = settings.project_id

    if not project_id:
        raise RuntimeError("FIREBASE_PROJECT_ID is required")

    try:
        firebase_app = firebase_admin.get_app(_FIREBASE_APP_NAME)
    except ValueError:
        firebase_app = firebase_admin.initialize_app(
            credential=_create_firebase_credential(settings),
            options={"projectId": project_id},
            name=_FIREBASE_APP_NAME,
        )

    if not isinstance(firebase_app, App):
        raise RuntimeError("Firebase Admin returned an unexpected application type")

    if firebase_app.project_id != project_id:
        raise RuntimeError("The Firebase app is initialized for a different project")

    return firebase_app


def verify_firebase_id_token(
    token: str,
    *,
    check_revoked: bool = False,
) -> Mapping[str, Any]:
    """Verify a Firebase ID token with the official Admin SDK.

    Args:
        token: Raw Firebase ID token received from the client's bearer header.
        check_revoked: Whether Firebase should also check server-side revocation.
            Revocation checks are disabled by default because they require an
            additional network request per verification.

    Returns:
        Cryptographically verified Firebase claims, including ``sub`` and ``iss``.

    Raises:
        InvalidFirebaseTokenError: If the token is malformed, expired, disabled,
            or otherwise cannot be trusted.
        FirebaseUnavailableError: If Firebase's public certificate service cannot
            be reached temporarily.
        RuntimeError: If Firebase Admin has not been configured correctly.
    """
    firebase_app = get_firebase_app()

    try:
        return auth.verify_id_token(
            token,
            app=firebase_app,
            check_revoked=check_revoked,
            clock_skew_seconds=_CLOCK_SKEW_SECONDS,
        )
    except auth.CertificateFetchError as exc:
        raise FirebaseUnavailableError("Firebase token verification is unavailable") from exc
    except (auth.InvalidIdTokenError, auth.UserDisabledError, ValueError) as exc:
        raise InvalidFirebaseTokenError("Invalid Firebase ID token") from exc
