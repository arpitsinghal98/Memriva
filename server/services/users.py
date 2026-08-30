"""Resolve authenticated external identities to permanent Memriva users."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import User
from repositories.users import create_user_with_identity, find_user_by_identity


async def resolve_or_create_user(
    session: AsyncSession,
    issuer: str,
    subject: str,
    email: str | None,
    email_verified: bool,
    display_name: str | None,
    avatar_url: str | None,
) -> User:
    """Return the Memriva user for an identity, creating one when necessary.

    Existing identities require only the read-only repository lookup. A new
    identity and user are committed together as one transaction. If concurrent
    requests attempt the same first login, the database uniqueness constraint
    selects one winner; the losing transaction is rolled back and then returns
    the user created by the winner.

    Args:
        session: Open asynchronous SQLAlchemy session for the operation.
        issuer: Trusted authority from the verified token's ``iss`` claim.
        subject: External user identifier from the verified token's ``sub`` claim.
        email: Current contact email reported by the authentication provider.
        email_verified: Whether the provider has verified the email.
        display_name: Optional name reported by the authentication provider.
        avatar_url: Optional profile-image URL reported by the provider.

    Returns:
        The existing or newly created permanent Memriva user.

    Raises:
        IntegrityError: If creation fails and no concurrently created identity
            can be found after rolling back the failed transaction.
    """
    existing_user = await find_user_by_identity(session, issuer, subject)
    if existing_user is not None:
        return existing_user

    try:
        user = await create_user_with_identity(
            session,
            issuer=issuer,
            subject=subject,
            email=email,
            email_verified=email_verified,
            display_name=display_name,
            avatar_url=avatar_url,
        )
        await session.commit()
    except IntegrityError:
        await session.rollback()
        concurrently_created_user = await find_user_by_identity(session, issuer, subject)
        if concurrently_created_user is None:
            raise
        return concurrently_created_user

    return user
