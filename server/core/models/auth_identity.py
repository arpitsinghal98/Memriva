"""Map verified external authentication identities to permanent Memriva users."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base

if TYPE_CHECKING:
    from core.models.user import User


class AuthIdentity(Base):
    """Connect one external issuer and subject to a Memriva account.

    For Firebase, ``issuer`` is the verified token's ``iss`` claim and includes
    the Firebase project ID; ``subject`` is the ``sub`` claim containing the
    Firebase UID. Google, Apple, Microsoft, and password logins linked by Firebase
    share that same Firebase UID and therefore resolve to one row.

    Attributes:
        issuer: Trusted authority that issued the external identity.
        subject: User identifier that is unique within the issuer.
        user_id: Permanent Memriva user authenticated by this identity.
        created_at: Time at which the external identity was linked to Memriva.
        user: SQLAlchemy relationship to the owning Memriva account.
    """

    __tablename__ = "auth_identities"

    issuer: Mapped[str] = mapped_column(String(255), primary_key=True)
    subject: Mapped[str] = mapped_column(String(128), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    user: Mapped[User] = relationship(back_populates="auth_identities")
