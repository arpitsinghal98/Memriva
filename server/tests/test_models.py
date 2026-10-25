"""Test Memriva's SQLAlchemy model definitions."""

from typing import cast
from uuid import uuid7

from sqlalchemy import DateTime, Table, Text, Uuid
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.sql.schema import CallableColumnDefault

from models import Base, User


def test_model_base_starts_without_tables() -> None:
    """Provide one shared metadata registry for all application models."""
    assert issubclass(Base, DeclarativeBase)
    assert set(Base.metadata.tables) == {"users"}


def test_user_model_defines_identity_and_profile_columns() -> None:
    """Define the permanent account fields trusted by Memriva."""
    table = cast(Table, User.__table__)

    assert isinstance(table.c.id.type, Uuid)
    assert table.c.id.primary_key
    id_default = table.c.id.default
    assert isinstance(id_default, CallableColumnDefault)
    assert getattr(id_default.arg, "__wrapped__", None) is uuid7

    assert isinstance(table.c.firebase_uid.type, Text)
    assert not table.c.firebase_uid.nullable
    assert table.c.firebase_uid.unique

    assert isinstance(table.c.email.type, Text)
    assert not table.c.email.nullable
    assert isinstance(table.c.display_name.type, Text)
    assert table.c.display_name.nullable
    assert isinstance(table.c.avatar_url.type, Text)
    assert table.c.avatar_url.nullable


def test_user_model_defines_email_uniqueness_and_timestamps() -> None:
    """Keep emails case-insensitively unique and timestamps timezone-aware."""
    table = cast(Table, User.__table__)
    email_index = next(index for index in table.indexes if index.unique)

    assert email_index.name == "uq_users_email_lower"
    assert str(email_index.expressions[0]) == "lower(users.email)"

    for column_name in ("created_at", "updated_at"):
        column = table.c[column_name]
        assert isinstance(column.type, DateTime)
        assert column.type.timezone
        assert not column.nullable
        assert column.server_default is not None

    assert table.c.updated_at.onupdate is not None


def test_user_model_accepts_verified_profile_data() -> None:
    """Construct a typed user before SQLAlchemy applies insert-time defaults."""
    user = User(
        firebase_uid="firebase-user-1",
        email="user@example.com",
        display_name="Memriva User",
        avatar_url="https://example.com/avatar.png",
    )

    assert user.firebase_uid == "firebase-user-1"
    assert user.email == "user@example.com"
    assert user.display_name == "Memriva User"
    assert user.avatar_url == "https://example.com/avatar.png"
    assert isinstance(User.created_at.type, DateTime)
    assert isinstance(User.updated_at.type, DateTime)
