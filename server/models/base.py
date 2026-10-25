"""Define the shared base class for SQLAlchemy ORM models."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Collect metadata for every Memriva database model."""
