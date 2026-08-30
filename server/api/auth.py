"""Translate Firebase bearer tokens into authenticated FastAPI requests."""

from collections.abc import Mapping
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.auth import (
    FirebaseUnavailableError,
    InvalidFirebaseTokenError,
    verify_firebase_id_token,
)

type FirebaseClaims = Mapping[str, Any]

_bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized() -> HTTPException:
    """Build the standard unauthorized response used by protected endpoints.

    Returns:
        An HTTP 401 exception with the Bearer authentication challenge.
    """
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_firebase_claims(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> FirebaseClaims:
    """Authenticate a request and return its verified Firebase claims.

    FastAPI runs this function only on routes that declare it with ``Depends``.
    The function validates the bearer token through the Firebase Admin SDK and
    never trusts identity fields sent separately by the client.

    Args:
        credentials: Bearer credentials extracted from the Authorization header.

    Returns:
        Verified token claims. The ``sub`` claim is the Firebase user ID and the
        ``iss`` claim identifies the Firebase project that issued the token.

    Raises:
        HTTPException: With status 401 when credentials are missing or invalid,
            or status 503 when Firebase verification is temporarily unavailable.
    """
    if credentials is None:
        raise _unauthorized()

    try:
        return verify_firebase_id_token(credentials.credentials)
    except InvalidFirebaseTokenError as exc:
        raise _unauthorized() from exc
    except FirebaseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is temporarily unavailable",
        ) from exc
