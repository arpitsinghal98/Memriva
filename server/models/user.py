"""Define the permanent Memriva user account."""

from datetime import datetime
from uuid import UUID, uuid7

from sqlalchemy import DateTime, Text, UniqueConstraint, Uuid, func
from sqlalchemy.orm import Mapped, MappedColumn

from models.base import Base


class User(Base):
    """Permanent Memriva account associated with one Firebase identity."""

    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("firebase_uid", name="uq_users_firebase_uid"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )
    firebase_uid: Mapped[str] = MappedColumn[str](Text, nullable=False)
    email: Mapped[str] = MappedColumn[str](Text, nullable=False)
    created_at: Mapped[datetime] = MappedColumn[datetime](
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = MappedColumn[datetime](
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
