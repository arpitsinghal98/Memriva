"""Expose version-one operations for the authenticated Memriva account."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from auth import FirebasePrincipal, get_authenticated_user
from database import get_database_session
from services import get_or_create_user

router = APIRouter(prefix="/account", tags=["account"])


class AccountResponse(BaseModel):
    """Public representation of the authenticated Memriva account."""

    model_config = ConfigDict(from_attributes=True, frozen=True, strict=True)

    id: UUID
    email: EmailStr
    created_at: datetime
    updated_at: datetime


@router.put("", response_model=AccountResponse, operation_id="provisionAccount")
async def provision_account(
    principal: Annotated[
        FirebasePrincipal,
        Depends(get_authenticated_user),
    ],
    session: Annotated[
        AsyncSession,
        Depends(get_database_session),
    ],
) -> AccountResponse:
    """Create the authenticated account or return the existing account."""
    user = await get_or_create_user(
        session,
        firebase_uid=principal.uid,
        email=str(principal.email),
    )
    return AccountResponse.model_validate(user)
