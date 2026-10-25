"""Provide FastAPI dependencies for authenticated endpoints."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from auth.firebase import AuthenticationError, verify_google_id_token
from auth.identity import AuthenticatedIdentity

_bearer_scheme = HTTPBearer(auto_error=False)


def _authentication_required() -> HTTPException:
    """Build the standard authentication rejection returned by protected routes."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication credentials are required",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _authentication_invalid() -> HTTPException:
    """Build a rejection that does not reveal why credentials were invalid."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication credentials are invalid",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_authenticated_identity(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> AuthenticatedIdentity:
    """Verify a Bearer token and return its trusted Google identity."""
    if credentials is None:
        raise _authentication_required()

    if credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise _authentication_invalid()

    try:
        return verify_google_id_token(credentials.credentials)
    except AuthenticationError as error:
        raise _authentication_invalid() from error
