from collections.abc import Mapping
from typing import Any

import firebase_admin
from firebase_admin import App, auth

from core.config import get_settings

_CLOCK_SKEW_SECONDS = 30
_FIREBASE_APP_NAME = "memriva"


class InvalidFirebaseTokenError(Exception):
    """Raised when a Firebase ID token cannot be trusted."""


def get_firebase_app() -> App:
    project_id = get_settings().firebase_project_id

    if not project_id:
        raise RuntimeError("FIREBASE_PROJECT_ID is required")

    try:
        firebase_app = firebase_admin.get_app(_FIREBASE_APP_NAME)
    except ValueError:
        return firebase_admin.initialize_app(
            options={"projectId": project_id},
            name=_FIREBASE_APP_NAME,
        )

    if firebase_app.project_id != project_id:
        raise RuntimeError("The Firebase app is initialized for a different project")

    return firebase_app


def verify_firebase_id_token(
    token: str,
    *,
    check_revoked: bool = False,
) -> Mapping[str, Any]:
    firebase_app = get_firebase_app()

    try:
        return auth.verify_id_token(
            token,
            app=firebase_app,
            check_revoked=check_revoked,
            clock_skew_seconds=_CLOCK_SKEW_SECONDS,
        )
    except (auth.InvalidIdTokenError, auth.UserDisabledError, ValueError) as exc:
        raise InvalidFirebaseTokenError("Invalid Firebase ID token") from exc
