"""Drop the content checksum from recording chunks."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f31e6d092b47"
down_revision: str = "c4b18e3a75d2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Remove the checksum column from recording chunks."""
    op.drop_column("recording_chunks", "content_checksum")


def downgrade() -> None:
    """Restore the column with an empty checksum for existing rows."""
    op.add_column(
        "recording_chunks",
        sa.Column("content_checksum", sa.Text(), nullable=False, server_default=""),
    )
    op.alter_column("recording_chunks", "content_checksum", server_default=None)
