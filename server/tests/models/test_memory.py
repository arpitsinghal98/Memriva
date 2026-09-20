"""Test the Memriva memory ORM model definition."""

from sqlalchemy import ForeignKeyConstraint, Index, Table

from models import Memory


def test_memory_model_has_required_ownership_and_content_fields() -> None:
    """Require every memory to belong to a user and have a usable title."""
    table = Memory.__table__
    assert isinstance(table, Table)

    foreign_keys = {
        foreign_key.target_fullname: foreign_key.ondelete
        for constraint in table.constraints
        if isinstance(constraint, ForeignKeyConstraint)
        for foreign_key in constraint.elements
    }
    index_names = {index.name for index in table.indexes if isinstance(index, Index)}

    assert table.name == "memories"
    assert table.c.id.primary_key is True
    assert table.c.id.default is not None
    assert table.c.user_id.nullable is False
    assert table.c.title.nullable is False
    assert table.c.title.default is not None
    assert table.c.title.server_default is not None
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False
    assert foreign_keys == {"users.id": "CASCADE"}
    assert index_names == {"ix_memories_user_id"}
