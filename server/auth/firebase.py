"""Initialize and expose the Firebase Admin application."""

from functools import lru_cache

import firebase_admin
from firebase_admin import credentials

from config import get_settings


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
