"""Expose authentication infrastructure used by the Memriva API."""

from auth.dependencies import get_authenticated_identity
from auth.firebase import (
    AuthenticationError,
    InvalidAuthenticationTokenError,
    UnsupportedAuthenticationProviderError,
    UnverifiedAuthenticationEmailError,
    get_firebase_app,
    verify_google_id_token,
)
from auth.identity import AuthenticatedIdentity

__all__ = [
    "AuthenticatedIdentity",
    "AuthenticationError",
    "InvalidAuthenticationTokenError",
    "UnsupportedAuthenticationProviderError",
    "UnverifiedAuthenticationEmailError",
    "get_firebase_app",
    "get_authenticated_identity",
    "verify_google_id_token",
]
