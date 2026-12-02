"""Test the stored audio chunk model."""

from typing import cast
from uuid import uuid7

from sqlalchemy import DateTime, Enum, Integer, Table, Text, UniqueConstraint, Uuid
from sqlalchemy.dialects.postgresql import dialect
from sqlalchemy.schema import CreateTable
from sqlalchemy.sql.schema import CallableColumnDefault, DefaultClause

from models import RecordingChunk, RecordingChunkStatus


def test_recording_chunk_identifies_one_ordered_clip_per_recording() -> None:
    """Enforce clip identity, upload metadata, and unique sequence numbers."""
    table = cast(Table, RecordingChunk.__table__)

    assert isinstance(table.c.id.type, Uuid)
    assert table.c.id.primary_key
    id_default = table.c.id.default
    assert isinstance(id_default, CallableColumnDefault)
    assert getattr(id_default.arg, "__wrapped__", None) is uuid7
    assert isinstance(table.c.recording_id.type, Uuid)
    assert not table.c.recording_id.nullable
    assert {key.target_fullname for key in table.c.recording_id.foreign_keys} == {
        "recordings.id"
    }
    assert [
        list(constraint.columns.keys())
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    ] == [["recording_id", "sequence_number"]]

    assert "media_type" not in table.c
    assert "content_checksum" not in table.c
    for column_name in ("device_type", "storage_key"):
        column = table.c[column_name]
        assert isinstance(column.type, Text)
        assert not column.nullable
    for column_name in ("sequence_number", "duration_ms", "attempt_count"):
        column = table.c[column_name]
        assert isinstance(column.type, Integer)
        assert not column.nullable


def test_recording_chunk_defines_transcription_and_retry_fields() -> None:
    """Track the transcript, backend model, and time-based worker recovery."""
    table = cast(Table, RecordingChunk.__table__)

    status_type = table.c.status.type
    assert isinstance(status_type, Enum)
    assert status_type.enum_class is RecordingChunkStatus
    assert status_type.enums == ["pending", "processing", "completed", "failed"]
    status_default = table.c.status.server_default
    assert isinstance(status_default, DefaultClause)
    assert status_default.arg == "pending"
    attempt_default = table.c.attempt_count.server_default
    assert isinstance(attempt_default, DefaultClause)
    assert str(attempt_default.arg) == "0"

    for column_name in (
        "transcript_text",
        "transcription_provider",
        "transcription_model",
        "last_error",
    ):
        column = table.c[column_name]
        assert isinstance(column.type, Text)
        assert column.nullable

    for column_name in (
        "next_attempt_at",
        "lease_expires_at",
        "created_at",
        "updated_at",
    ):
        column = table.c[column_name]
        assert isinstance(column.type, DateTime)
        assert column.type.timezone
        assert column.nullable == (
            column_name in {"next_attempt_at", "lease_expires_at"}
        )


def test_recording_chunk_compiles_postgres_checks() -> None:
    """Reject invalid sequencing and incomplete worker states in the schema."""
    table = cast(Table, RecordingChunk.__table__)
    sql = str(CreateTable(table).compile(dialect=dialect()))

    assert "CHECK (sequence_number >= 0)" in sql
    assert "CHECK (duration_ms > 0)" in sql
    assert "CHECK (attempt_count >= 0)" in sql
    assert "CHECK ((status = 'processing') = (lease_expires_at IS NOT NULL))" in sql
    assert "CHECK (status <> 'completed' OR transcript_text IS NOT NULL)" in sql
