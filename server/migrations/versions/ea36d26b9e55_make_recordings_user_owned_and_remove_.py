"""Make recordings user-owned and remove memories.

Revision ID: ea36d26b9e55
Revises: 46c733d4e6a1
Create Date: 2026-09-20 02:25:36.315682

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "ea36d26b9e55"
down_revision: str | Sequence[str] | None = "46c733d4e6a1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Move shared memory data onto recordings before removing memories."""
    device_type = sa.Enum(
        "iphone",
        name="recording_chunk_device_type",
        native_enum=False,
    )

    op.add_column(
        "recording_chunks",
        sa.Column(
            "device_type",
            device_type,
            server_default="iphone",
            nullable=False,
        ),
    )
    op.create_check_constraint(
        "recording_chunk_device_type",
        "recording_chunks",
        "device_type IN ('iphone')",
    )
    op.alter_column(
        "recording_chunks",
        "device_type",
        existing_type=device_type,
        server_default=None,
    )

    op.add_column("recordings", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column(
        "recordings",
        sa.Column(
            "title",
            sa.Text(),
            server_default="Untitled recording",
            nullable=False,
        ),
    )
    op.add_column(
        "recordings",
        sa.Column(
            "timezone",
            sa.Text(),
            server_default="UTC",
            nullable=False,
        ),
    )

    op.execute(
        sa.text(
            """
            UPDATE recordings AS recording
            SET user_id = memory.user_id,
                title = memory.title
            FROM memories AS memory
            WHERE recording.memory_id = memory.id
            """
        )
    )

    op.alter_column(
        "recordings",
        "user_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )
    op.alter_column(
        "recordings",
        "timezone",
        existing_type=sa.Text(),
        server_default=None,
    )
    op.create_index(
        "ix_recordings_user_id",
        "recordings",
        ["user_id"],
        unique=False,
    )
    op.create_foreign_key(
        "recordings_user_id_fkey",
        "recordings",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.drop_constraint(
        "recordings_memory_id_fkey",
        "recordings",
        type_="foreignkey",
    )
    op.drop_index("ix_recordings_memory_id", table_name="recordings")
    op.drop_column("recordings", "memory_id")
    op.drop_index("ix_memories_user_id", table_name="memories")
    op.drop_table("memories")


def downgrade() -> None:
    """Restore memories and their recording ownership relationship."""
    op.create_table(
        "memories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column(
            "title",
            sa.Text(),
            server_default="Untitled memory",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="memories_user_id_fkey",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="memories_pkey"),
    )
    op.create_index(
        "ix_memories_user_id",
        "memories",
        ["user_id"],
        unique=False,
    )
    op.add_column(
        "recordings",
        sa.Column("memory_id", sa.Uuid(), nullable=True),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO memories (id, user_id, title, created_at, updated_at)
            SELECT id, user_id, title, created_at, updated_at
            FROM recordings
            """
        )
    )
    op.execute(sa.text("UPDATE recordings SET memory_id = id"))
    op.alter_column(
        "recordings",
        "memory_id",
        existing_type=sa.Uuid(),
        nullable=False,
    )
    op.create_index(
        "ix_recordings_memory_id",
        "recordings",
        ["memory_id"],
        unique=False,
    )
    op.create_foreign_key(
        "recordings_memory_id_fkey",
        "recordings",
        "memories",
        ["memory_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.drop_constraint(
        "recordings_user_id_fkey",
        "recordings",
        type_="foreignkey",
    )
    op.drop_index("ix_recordings_user_id", table_name="recordings")
    op.drop_column("recordings", "timezone")
    op.drop_column("recordings", "title")
    op.drop_column("recordings", "user_id")
    op.drop_constraint(
        "recording_chunk_device_type",
        "recording_chunks",
        type_="check",
    )
    op.drop_column("recording_chunks", "device_type")
