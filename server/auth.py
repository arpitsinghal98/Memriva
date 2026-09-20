"""Authenticate protected API requests with Firebase ID tokens."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from firebase_admin import auth as firebase_auth
from pydantic import BaseModel, ConfigDict, EmailStr

from firebase import get_firebase_app

_bearer_scheme = HTTPBearer(auto_error=False)


class _FirebaseTokenClaims(BaseModel):
    """Strictly validated claims required from a verified Firebase ID token."""

    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)

    uid: str
    email: EmailStr
    email_verified: bool


class FirebasePrincipal(BaseModel):
    """Verified Firebase identity attached to an authenticated request."""

    model_config = ConfigDict(frozen=True, strict=True)

    uid: str
    email: EmailStr


def _unauthorized() -> HTTPException:
    """Create the standard response used for failed authentication."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Valid authentication credentials are required.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _email_verification_required() -> HTTPException:
    """Reject a valid identity that has not verified its email address."""
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Email verification is required.",
    )


def get_authenticated_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(_bearer_scheme),
    ],
) -> FirebasePrincipal:
    """Verify a Firebase ID token and return its stable identity details."""
    if credentials is None:
        raise _unauthorized()

    try:
        claims = _FirebaseTokenClaims.model_validate(
            firebase_auth.verify_id_token(
                credentials.credentials,
                app=get_firebase_app(),
            )
        )
    except ValueError, firebase_auth.InvalidIdTokenError:
        raise _unauthorized() from None

    if not claims.email_verified:
        raise _email_verification_required()

    return FirebasePrincipal(uid=claims.uid, email=claims.email)
