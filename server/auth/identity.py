"""Define the trusted identity produced by authentication providers."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, HttpUrl


class AuthenticatedIdentity(BaseModel):
    """Represent a verified Google identity used by backend services."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    firebase_uid: str
    email: EmailStr
    email_verified: Literal[True]
    display_name: str | None = None
    avatar_url: HttpUrl | None = None
