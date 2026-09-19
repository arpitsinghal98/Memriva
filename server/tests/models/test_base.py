"""Test the shared SQLAlchemy declarative base."""

from models import Base


def test_base_collects_memriva_table_metadata() -> None:
    """Register application models in one shared metadata collection."""
    assert "users" in Base.metadata.tables
