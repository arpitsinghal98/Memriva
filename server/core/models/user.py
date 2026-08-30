"""Define Memriva users independently from external authentication accounts."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlalchemy import Boolean, DateTime, Enum, String, Text, Uuid, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base

if TYPE_CHECKING:
    from core.models.auth_identity import AuthIdentity


class UserStatus(StrEnum):
    """Represent whether a Memriva account may use protected application features."""

    ACTIVE = "active"
    SUSPENDED = "suspended"


class User(Base):
    """Represent a permanent Memriva account.

    This internal account remains stable if a user links another login method or
    Memriva replaces Firebase in the future. Domain tables such as notes,
    subscriptions, and transcriptions must reference ``User.id`` rather than an
    email address or Firebase UID.

    Attributes:
        id: Time-ordered UUIDv7 used as the internal account identifier.
        email: Current contact-email snapshot from Firebase. It is nullable and
            deliberately not unique because email is mutable and is not identity.
        email_verified: Whether Firebase verified the current email snapshot.
        display_name: Optional name displayed in the Memriva interface.
        avatar_url: Optional profile-image location supplied by the user or login
            provider.
        status: Application-level access state independent of Firebase's state.
        created_at: Time at which the Memriva account was created.
        updated_at: Time at which mutable account data was last changed through
            SQLAlchemy.
        auth_identities: External identities that can authenticate as this user.
    """

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid7,
    )
    email: Mapped[str | None] = mapped_column(String(320))
    email_verified: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )
    display_name: Mapped[str | None] = mapped_column(String(200))
    avatar_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[UserStatus] = mapped_column(
        Enum(
            UserStatus,
            name="user_status",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda statuses: [status.value for status in statuses],
            length=32,
        ),
        nullable=False,
        default=UserStatus.ACTIVE,
        server_default=UserStatus.ACTIVE.value,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    auth_identities: Mapped[list[AuthIdentity]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
