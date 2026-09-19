"""Provide database operations for Memriva users."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User


async def create_user(
    session: AsyncSession,
    firebase_uid: str,
    email: str,
) -> User:
    """Add a new Memriva user to the current database transaction."""
    user = User(firebase_uid=firebase_uid, email=email)
    session.add(user)
    await session.flush()
    return user


async def find_user_by_firebase_uid(
    session: AsyncSession,
    firebase_uid: str,
) -> User | None:
    """Return the user associated with a Firebase UID, if one exists."""
    statement = select(User).where(User.firebase_uid == firebase_uid)
    return await session.scalar(statement)
