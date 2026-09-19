"""Coordinate application workflows for Memriva users."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import User
from repositories import create_user, find_user_by_firebase_uid


async def get_or_create_user(
    session: AsyncSession,
    firebase_uid: str,
    email: str,
) -> User:
    """Return an existing user or atomically create the first account record."""
    try:
        async with session.begin():
            user = await find_user_by_firebase_uid(session, firebase_uid)
            if user is not None:
                return user

            return await create_user(session, firebase_uid, email)
    except IntegrityError:
        concurrently_created_user = await find_user_by_firebase_uid(
            session,
            firebase_uid,
        )
        if concurrently_created_user is None:
            raise

        return concurrently_created_user
