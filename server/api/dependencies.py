"""Resolve the Memriva accounts required by protected API routes."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from auth import AuthenticatedIdentity, get_authenticated_identity
from database import get_database_session
from repositories import find_user_by_firebase_uid


async def get_current_user_id(
    identity: Annotated[AuthenticatedIdentity, Depends(get_authenticated_identity)],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> UUID:
    """Resolve the internal UUID for the request's verified Firebase identity."""
    user = await find_user_by_firebase_uid(session, identity.firebase_uid)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Initialize your Memriva account",
        )
    return user.id
