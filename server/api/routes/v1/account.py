"""Expose operations for the currently authenticated Memriva account."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, EmailStr

from api.auth import get_current_user
from models import User, UserStatus

router = APIRouter(prefix="/account", tags=["account"])


class AccountResponse(BaseModel):
    """Represent the safe account fields returned to an authenticated client.

    Attributes:
        id: Permanent internal Memriva account identifier.
        email: Required contact email validated from the Firebase token.
        email_verified: Whether Firebase verified the current email.
        display_name: Optional name displayed in the Memriva interface.
        avatar_url: Optional profile-image location.
        status: Application-level account access status.
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    email_verified: bool
    display_name: str | None
    avatar_url: str | None
    status: UserStatus


@router.get("", response_model=AccountResponse)
async def get_account(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Return the permanent account belonging to the verified caller.

    Args:
        current_user: Memriva user resolved from the request's Firebase token.

    Returns:
        The authenticated user's safe account details.
    """
    return current_user
