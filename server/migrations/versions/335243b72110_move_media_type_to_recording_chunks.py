"""move media type to recording chunks

Revision ID: 335243b72110
Revises: ea36d26b9e55
Create Date: 2026-09-20 02:35:32.726662

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "335243b72110"
down_revision: str | Sequence[str] | None = "ea36d26b9e55"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Copy each recording's media type onto its existing chunks."""
    op.add_column(
        "recording_chunks",
        sa.Column("media_type", sa.Text(), nullable=True),
    )
    op.execute(
        sa.text(
            """
            UPDATE recording_chunks AS chunk
            SET media_type = recording.media_type
            FROM recordings AS recording
            WHERE chunk.recording_id = recording.id
            """
        )
    )
    op.alter_column(
        "recording_chunks",
        "media_type",
        existing_type=sa.Text(),
        nullable=False,
    )
    op.drop_column("recordings", "media_type")


def downgrade() -> None:
    """Restore one recording-level media type from its first chunk."""
    op.add_column(
        "recordings",
        sa.Column("media_type", sa.Text(), nullable=True),
    )
    op.execute(
        sa.text(
            """
            UPDATE recordings AS recording
            SET media_type = COALESCE(
                (
                    SELECT chunk.media_type
                    FROM recording_chunks AS chunk
                    WHERE chunk.recording_id = recording.id
                    ORDER BY chunk.sequence_number
                    LIMIT 1
                ),
                'application/octet-stream'
            )
            """
        )
    )
    op.alter_column(
        "recordings",
        "media_type",
        existing_type=sa.Text(),
        nullable=False,
    )
    op.drop_column("recording_chunks", "media_type")
