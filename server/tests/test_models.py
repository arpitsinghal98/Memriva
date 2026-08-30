"""Verify user and authentication-identity SQLAlchemy metadata."""

from sqlalchemy import Enum, inspect

from core.database import Base
from models import AuthIdentity, User, UserStatus, metadata


def test_user_tables_are_registered() -> None:
    """Register both identity tables on the shared migration metadata."""
    assert metadata is Base.metadata
    assert User.__table__ is metadata.tables["users"]
    assert AuthIdentity.__table__ is metadata.tables["auth_identities"]


def test_user_ids_are_uuidv7() -> None:
    """Generate time-ordered UUIDv7 values for internal Memriva users."""
    id_default = User.__table__.c.id.default

    assert id_default is not None
    assert id_default.arg(None).version == 7


def test_user_email_is_required() -> None:
    """Prevent permanent Memriva accounts from storing a null email."""
    assert User.__table__.c.email.nullable is False


def test_user_status_values_are_constrained() -> None:
    """Restrict persisted user status values to supported application states."""
    status_type = User.__table__.c.status.type

    assert isinstance(status_type, Enum)
    assert status_type.enums == [UserStatus.ACTIVE.value, UserStatus.SUSPENDED.value]


def test_auth_identity_uses_issuer_and_subject_as_its_identity() -> None:
    """Uniquely identify external accounts by their issuer and subject pair."""
    primary_key_columns = [column.name for column in inspect(AuthIdentity).primary_key]

    assert primary_key_columns == ["issuer", "subject"]


def test_auth_identity_belongs_to_a_user() -> None:
    """Cascade identity cleanup when its permanent Memriva user is deleted."""
    user_id = AuthIdentity.__table__.c.user_id
    foreign_key = next(iter(user_id.foreign_keys))

    assert foreign_key.target_fullname == "users.id"
    assert foreign_key.ondelete == "CASCADE"
    assert user_id.index is True
