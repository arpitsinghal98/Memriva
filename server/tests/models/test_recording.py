"""Test the Memriva recording ORM model definition."""

from sqlalchemy import Enum, ForeignKeyConstraint, Index, Table

from models import Recording, RecordingStatus


def test_recording_status_defines_the_complete_lifecycle() -> None:
    """Keep persisted lifecycle values explicit and stable."""
    assert [status.value for status in RecordingStatus] == [
        "recording",
        "finalizing",
        "queued",
        "transcribing",
        "completed",
        "failed",
    ]


def test_recording_model_has_required_lifecycle_fields() -> None:
    """Require ownership, lifecycle state, timing, and failure information."""
    table = Recording.__table__
    assert isinstance(table, Table)

    foreign_keys = {
        foreign_key.target_fullname: foreign_key.ondelete
        for constraint in table.constraints
        if isinstance(constraint, ForeignKeyConstraint)
        for foreign_key in constraint.elements
    }
    index_names = {index.name for index in table.indexes if isinstance(index, Index)}
    status_type = table.c.status.type

    assert table.name == "recordings"
    assert table.c.id.primary_key is True
    assert table.c.id.default is not None
    assert table.c.user_id.nullable is False
    assert table.c.title.nullable is False
    assert table.c.title.default is not None
    assert table.c.title.server_default is not None
    assert table.c.timezone.nullable is False
    assert table.c.media_type.nullable is False
    assert table.c.transcript_text.nullable is False
    assert table.c.transcript_text.default is not None
    assert table.c.transcript_text.server_default is not None
    assert table.c.language_code.nullable is True
    assert table.c.transcription_provider.nullable is False
    assert table.c.transcription_model_id.nullable is False
    assert table.c.status.nullable is False
    assert table.c.status.default is not None
    assert table.c.status.server_default is not None
    assert isinstance(status_type, Enum)
    assert status_type.enums == [status.value for status in RecordingStatus]
    assert table.c.started_at.nullable is False
    assert table.c.stopped_at.nullable is True
    assert table.c.duration_ms.nullable is True
    assert table.c.failure_reason.nullable is True
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False
    assert foreign_keys == {"users.id": "CASCADE"}
    assert index_names == {"ix_recordings_user_id"}
