"""Translate Firebase bearer tokens into authenticated FastAPI requests."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth import (
    FirebaseUnavailableError,
    InvalidFirebaseTokenError,
    verify_firebase_id_token,
)
from core.database import get_database_session
from models import User
from services.users import resolve_or_create_user


class FirebaseClaims(BaseModel):
    """Represent the verified Firebase claims required by Memriva.

    Pydantic validates the external token payload at the API boundary so the
    rest of the application receives named, strictly typed values rather than an
    unstructured mapping. Unknown Firebase claims are intentionally ignored.

    Attributes:
        issuer: Firebase project authority from the standard ``iss`` claim.
        subject: Stable Firebase user identifier from the standard ``sub`` claim.
        email: Required, validated email used by the Memriva account.
        email_verified: Whether Firebase verified the email address.
        display_name: Optional profile name from Firebase's ``name`` claim.
        avatar_url: Optional profile image from Firebase's ``picture`` claim.
    """

    model_config = ConfigDict(extra="ignore", strict=True)

    issuer: str = Field(validation_alias="iss", min_length=1, max_length=255)
    subject: str = Field(validation_alias="sub", min_length=1, max_length=128)
    email: EmailStr
    email_verified: bool
    display_name: str | None = Field(
        default=None,
        validation_alias="name",
        max_length=200,
    )
    avatar_url: str | None = Field(default=None, validation_alias="picture")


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
        decoded_claims = verify_firebase_id_token(credentials.credentials)
        return FirebaseClaims.model_validate(decoded_claims)
    except InvalidFirebaseTokenError as exc:
        raise _unauthorized() from exc
    except ValidationError as exc:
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
        issuer=claims.issuer,
        subject=claims.subject,
        email=claims.email,
        email_verified=claims.email_verified,
        display_name=claims.display_name,
        avatar_url=claims.avatar_url,
    )
