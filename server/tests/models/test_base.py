"""Test the shared SQLAlchemy model registry."""

from sqlalchemy.orm import DeclarativeBase

from models import Base


def test_model_base_registers_application_tables() -> None:
    """Register all application tables for SQLAlchemy and Alembic."""
    assert issubclass(Base, DeclarativeBase)
    assert set(Base.metadata.tables) == {"recording_chunks", "recordings", "users"}
