"""Expose authentication infrastructure used by the Memriva API."""

from auth.firebase import get_firebase_app

__all__ = ["get_firebase_app"]
