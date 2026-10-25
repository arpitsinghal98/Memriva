"""Define version-one account API contracts."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, EmailStr, HttpUrl
from sqlalchemy.ext.asyncio import AsyncSession

from auth import AuthenticatedIdentity, get_authenticated_identity
from database import get_database_session
from services import get_or_create_user

router = APIRouter(tags=["account"])


class AccountResponse(BaseModel):
    """Represent the authenticated user's public Memriva account."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        from_attributes=True,
        strict=True,
    )

    id: UUID
    email: EmailStr
    display_name: str | None
    avatar_url: HttpUrl | None
    created_at: datetime
    updated_at: datetime


@router.put(
    "/account",
    response_model=AccountResponse,
    operation_id="upsertAccount",
)
async def upsert_account(
    identity: Annotated[
        AuthenticatedIdentity,
        Depends(get_authenticated_identity),
    ],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> AccountResponse:
    """Return the authenticated user's account, creating it when absent."""
    user = await get_or_create_user(session, identity)
    return AccountResponse.model_validate(user)
