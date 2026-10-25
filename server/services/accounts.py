"""Coordinate Memriva account creation from verified identities."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth import AuthenticatedIdentity
from models import User
from repositories import create_user, find_user_by_firebase_uid


async def get_or_create_user(
    session: AsyncSession,
    identity: AuthenticatedIdentity,
) -> User:
    """Return the identity's user, creating it atomically when absent."""
    existing_user = await find_user_by_firebase_uid(
        session,
        identity.firebase_uid,
    )
    if existing_user is not None:
        return existing_user

    try:
        user = await create_user(
            session,
            firebase_uid=identity.firebase_uid,
            email=str(identity.email),
            display_name=identity.display_name,
            avatar_url=str(identity.avatar_url) if identity.avatar_url else None,
        )
        await session.commit()
    except IntegrityError:
        await session.rollback()
        existing_user = await find_user_by_firebase_uid(
            session,
            identity.firebase_uid,
        )
        if existing_user is None:
            raise
        return existing_user

    return user
