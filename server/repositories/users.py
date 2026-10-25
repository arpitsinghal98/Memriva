"""Provide database operations for Memriva users."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User


async def find_user_by_firebase_uid(
    session: AsyncSession,
    firebase_uid: str,
) -> User | None:
    """Return the user linked to a Firebase UID, if one exists."""
    statement = select(User).where(User.firebase_uid == firebase_uid)
    return await session.scalar(statement)


async def create_user(
    session: AsyncSession,
    *,
    firebase_uid: str,
    email: str,
    display_name: str | None,
    avatar_url: str | None,
) -> User:
    """Insert a user without committing the surrounding transaction."""
    user = User(
        firebase_uid=firebase_uid,
        email=email,
        display_name=display_name,
        avatar_url=avatar_url,
    )
    session.add(user)
    await session.flush()
    await session.refresh(user)
    return user
