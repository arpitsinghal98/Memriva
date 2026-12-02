"""Drop the media type column from recording chunks."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c4b18e3a75d2"
down_revision: str = "c55c3cf424c9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Remove the redundant chunk column."""
    op.drop_column("recording_chunks", "media_type")


def downgrade() -> None:
    """Restore the column with a generic type for existing rows."""
    op.add_column(
        "recording_chunks",
        sa.Column(
            "media_type",
            sa.Text(),
            nullable=False,
            server_default="application/octet-stream",
        ),
    )
    op.alter_column("recording_chunks", "media_type", server_default=None)
