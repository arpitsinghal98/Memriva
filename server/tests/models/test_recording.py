"""Test the recording session model."""

from typing import cast
from uuid import uuid7

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, Table, Text, Uuid
from sqlalchemy.sql.schema import CallableColumnDefault, DefaultClause

from models import Recording, RecordingStatus


def test_recording_model_defines_ownership_and_session_fields() -> None:
    """Keep recording ownership, timestamps, and generated text in the session."""
    table = cast(Table, Recording.__table__)

    assert isinstance(table.c.id.type, Uuid)
    assert table.c.id.primary_key
    id_default = table.c.id.default
    assert isinstance(id_default, CallableColumnDefault)
    assert getattr(id_default.arg, "__wrapped__", None) is uuid7
    assert isinstance(table.c.user_id.type, Uuid)
    assert not table.c.user_id.nullable
    assert table.c.user_id.index
    assert {key.target_fullname for key in table.c.user_id.foreign_keys} == {"users.id"}

    for column_name in ("title", "summary"):
        assert isinstance(table.c[column_name].type, Text)
        assert table.c[column_name].nullable

    assert isinstance(table.c.timezone.type, Text)
    assert not table.c.timezone.nullable
    assert isinstance(table.c.is_active.type, Boolean)
    assert not table.c.is_active.nullable
    active_default = table.c.is_active.server_default
    assert isinstance(active_default, DefaultClause)
    assert str(active_default.arg) == "true"
    assert {"chunk_count", "expected_chunk_count"}.isdisjoint(table.c.keys())

    for column_name in ("started_at", "stopped_at", "created_at", "updated_at"):
        column = table.c[column_name]
        assert isinstance(column.type, DateTime)
        assert column.type.timezone
        assert column.nullable == (column_name == "stopped_at")


def test_recording_model_defines_lifecycle_constraints() -> None:
    """Persist lifecycle values and enforce the requirements for each state."""
    table = cast(Table, Recording.__table__)

    status_type = table.c.status.type
    assert isinstance(status_type, Enum)
    assert status_type.enum_class is RecordingStatus
    assert status_type.enums == [
        "recording",
        "processing",
        "summarizing",
        "completed",
        "failed",
    ]
    status_default = table.c.status.server_default
    assert isinstance(status_default, DefaultClause)
    assert status_default.arg == "recording"

    assert "failed_stage" not in table.c

    assert {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint)
    } == {
        "ck_recordings_completed_summary",
        "ck_recordings_status",
        "ck_recordings_stop_time",
    }
