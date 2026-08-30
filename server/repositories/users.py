"""Query permanent Memriva users by their verified external identities."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import AuthIdentity, User


async def create_user_with_identity(
    session: AsyncSession,
    issuer: str,
    subject: str,
    email: str | None,
    email_verified: bool,
    display_name: str | None,
    avatar_url: str | None,
) -> User:
    """Create a Memriva user linked to one verified external identity.

    Both records are added to the caller's current database transaction. The
    session is flushed so database-generated values and constraint errors become
    available, but the transaction is not committed here. The caller remains
    responsible for committing or rolling back the complete operation.

    Args:
        session: Open asynchronous SQLAlchemy session used for the inserts.
        issuer: Trusted authority that issued the external identity.
        subject: User identifier that is unique within the issuer.
        email: Current contact email reported by the authentication provider.
        email_verified: Whether the provider has verified the email.
        display_name: Optional name reported by the authentication provider.
        avatar_url: Optional profile-image URL reported by the provider.

    Returns:
        The newly created Memriva user linked to the external identity.
    """
    user = User(
        email=email,
        email_verified=email_verified,
        display_name=display_name,
        avatar_url=avatar_url,
    )
    user.auth_identities.append(
        AuthIdentity(
            issuer=issuer,
            subject=subject,
        )
    )

    session.add(user)
    await session.flush()

    return user


async def find_user_by_identity(
    session: AsyncSession,
    issuer: str,
    subject: str,
) -> User | None:
    """Find the Memriva user linked to an external identity.

    The lookup uses one SQL query that joins ``auth_identities`` to ``users``.
    Callers must supply the issuer and subject from an already verified token;
    this function performs database lookup only and does not authenticate tokens.

    Args:
        session: Open asynchronous SQLAlchemy session used for the query.
        issuer: Trusted authority that issued the external identity.
        subject: User identifier that is unique within the issuer.

    Returns:
        The linked Memriva user, or ``None`` when the identity is unknown.
    """
    result = await session.execute(
        select(User)
        .join(AuthIdentity, AuthIdentity.user_id == User.id)
        .where(
            AuthIdentity.issuer == issuer,
            AuthIdentity.subject == subject,
        )
    )
    return result.scalar_one_or_none()
