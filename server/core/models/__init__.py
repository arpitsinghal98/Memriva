"""Export every SQLAlchemy model and the metadata used by Alembic discovery."""

from core.database import Base
from core.models.auth_identity import AuthIdentity
from core.models.user import User, UserStatus

metadata = Base.metadata

__all__ = ["AuthIdentity", "User", "UserStatus", "metadata"]
