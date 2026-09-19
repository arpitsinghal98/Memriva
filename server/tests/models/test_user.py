"""Test the Memriva user ORM model definition."""

from sqlalchemy import Table, UniqueConstraint

from models import User


def test_user_model_has_required_identity_constraints() -> None:
    """Require stable Firebase identity and email values for every user."""
    table = User.__table__
    assert isinstance(table, Table)

    unique_constraint_names = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    }

    assert table.name == "users"
    assert table.c.id.primary_key is True
    assert table.c.id.default is not None
    assert table.c.firebase_uid.nullable is False
    assert table.c.email.nullable is False
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False
    assert unique_constraint_names == {
        "uq_users_email",
        "uq_users_firebase_uid",
    }
