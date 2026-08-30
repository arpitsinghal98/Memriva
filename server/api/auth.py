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
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> FirebaseClaims:
    """Return verified Firebase claims for an authenticated request."""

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
