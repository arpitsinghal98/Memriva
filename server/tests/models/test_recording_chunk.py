"""Test the Memriva recording chunk ORM model definition."""

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Table, UniqueConstraint

from models import RecordingChunk


def test_recording_chunk_model_tracks_external_audio_objects() -> None:
    """Require ordered, verifiable metadata for every stored audio chunk."""
    table = RecordingChunk.__table__
    assert isinstance(table, Table)

    foreign_keys = {
        foreign_key.target_fullname: foreign_key.ondelete
        for constraint in table.constraints
        if isinstance(constraint, ForeignKeyConstraint)
        for foreign_key in constraint.elements
    }
    unique_constraint_names = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    }
    check_constraint_names = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert table.name == "recording_chunks"
    assert table.c.id.primary_key is True
    assert table.c.id.default is not None
    assert table.c.recording_id.nullable is False
    assert table.c.sequence_number.nullable is False
    assert table.c.storage_key.nullable is False
    assert table.c.size_bytes.nullable is False
    assert table.c.duration_ms.nullable is False
    assert table.c.checksum_sha256.nullable is False
    assert table.c.transcript_text.nullable is True
    assert table.c.uploaded_at.nullable is True
    assert table.c.transcribed_at.nullable is True
    assert table.c.created_at.nullable is False
    assert table.c.updated_at.nullable is False
    assert foreign_keys == {"recordings.id": "CASCADE"}
    assert unique_constraint_names == {
        "uq_recording_chunks_recording_id_sequence_number",
        "uq_recording_chunks_storage_key",
    }
    assert check_constraint_names == {
        "ck_recording_chunks_duration_ms_positive",
        "ck_recording_chunks_sequence_number_nonnegative",
        "ck_recording_chunks_size_bytes_positive",
    }
