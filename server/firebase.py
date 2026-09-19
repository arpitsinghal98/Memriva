"""Initialize and provide the Firebase Admin application."""

from functools import lru_cache

import firebase_admin
from firebase_admin import App, credentials

from config import get_settings


@lru_cache(maxsize=1)
def get_firebase_app() -> App:
    """Initialize Firebase Admin once and reuse the application instance."""
    settings = get_settings()

    credential = credentials.Certificate(
        {
            "type": "service_account",
            "project_id": settings.firebase_project_id,
            "client_email": settings.firebase_client_email,
            "private_key": settings.firebase_private_key.get_secret_value(),
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    )

    app = firebase_admin.initialize_app(credential)
    if not isinstance(app, App):
        raise TypeError("Firebase Admin returned an unexpected application type.")

    return app
