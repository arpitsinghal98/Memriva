"""Expose typed, environment-backed settings grouped by responsibility."""

from core.config.app import AppSettings, get_app_settings
from core.config.database import DatabaseSettings, get_database_settings
from core.config.firebase import FirebaseSettings, get_firebase_settings

__all__ = [
    "AppSettings",
    "DatabaseSettings",
    "FirebaseSettings",
    "get_app_settings",
    "get_database_settings",
    "get_firebase_settings",
]
