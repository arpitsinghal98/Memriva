from sqlalchemy import Enum

from core.database import Base
from core.models import AuthIdentity, User, UserStatus


def test_user_tables_are_registered() -> None:
    assert User.__table__ is Base.metadata.tables["users"]
    assert AuthIdentity.__table__ is Base.metadata.tables["auth_identities"]


def test_user_ids_are_uuidv7() -> None:
    id_default = User.__table__.c.id.default

    assert id_default is not None
    assert id_default.arg(None).version == 7


def test_user_status_values_are_constrained() -> None:
    status_type = User.__table__.c.status.type

    assert isinstance(status_type, Enum)
    assert status_type.enums == [UserStatus.ACTIVE.value, UserStatus.SUSPENDED.value]


def test_auth_identity_uses_issuer_and_subject_as_its_identity() -> None:
    primary_key_columns = [column.name for column in AuthIdentity.__table__.primary_key.columns]

    assert primary_key_columns == ["issuer", "subject"]


def test_auth_identity_belongs_to_a_user() -> None:
    user_id = AuthIdentity.__table__.c.user_id
    foreign_key = next(iter(user_id.foreign_keys))

    assert foreign_key.target_fullname == "users.id"
    assert foreign_key.ondelete == "CASCADE"
    assert user_id.index is True
