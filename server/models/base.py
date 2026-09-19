"""Define the shared base for Memriva's SQLAlchemy models."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Collect table metadata declared by Memriva's ORM models."""
