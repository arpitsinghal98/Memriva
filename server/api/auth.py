"""Translate Firebase bearer tokens into authenticated FastAPI requests."""

from collections.abc import Mapping
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth import (
    FirebaseUnavailableError,
    InvalidFirebaseTokenError,
    verify_firebase_id_token,
)
from core.database import get_database_session
from models import User
from services.users import resolve_or_create_user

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


async def get_current_user(
    claims: Annotated[FirebaseClaims, Depends(get_firebase_claims)],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> User:
    """Resolve verified Firebase claims to a permanent Memriva user.

    FastAPI first runs the token-verification and database-session dependencies.
    This final authentication boundary maps Firebase's stable issuer and subject
    to Memriva's internal user, creating that user on their first request.

    Args:
        claims: Cryptographically verified claims from the Firebase ID token.
        session: Request-scoped asynchronous SQLAlchemy session.

    Returns:
        The permanent Memriva user making the authenticated request.
    """
    return await resolve_or_create_user(
        session,
        issuer=claims["iss"],
        subject=claims["sub"],
        email=claims.get("email"),
        email_verified=claims.get("email_verified") is True,
        display_name=claims.get("name"),
        avatar_url=claims.get("picture"),
    )
