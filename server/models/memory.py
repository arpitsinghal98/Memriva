"""Define a durable memory owned by a Memriva user."""

from datetime import datetime
from uuid import UUID, uuid7

from sqlalchemy import DateTime, ForeignKey, Index, Text, Uuid, func
from sqlalchemy.orm import Mapped, MappedColumn

from models.base import Base


class Memory(Base):
    """User-owned container for captured content and its future derivatives."""

    __tablename__ = "memories"
    __table_args__ = (Index("ix_memories_user_id", "user_id"),)

    id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )
    user_id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = MappedColumn[str](
        Text,
        nullable=False,
        default="Untitled memory",
        server_default="Untitled memory",
    )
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
