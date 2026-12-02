"""Define a stored audio chunk and its transcription lifecycle."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid7

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class RecordingChunkStatus(StrEnum):
    """Track queued, claimed, completed, and terminally failed transcriptions."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RecordingChunk(Base):
    """Store the metadata and transcription state of one uploaded audio clip."""

    __tablename__ = "recording_chunks"
    __table_args__ = (
        UniqueConstraint(
            "recording_id",
            "sequence_number",
            name="uq_recording_chunks_recording_sequence",
        ),
        CheckConstraint(
            "sequence_number >= 0",
            name="ck_recording_chunks_sequence_nonnegative",
        ),
        CheckConstraint(
            "duration_ms > 0", name="ck_recording_chunks_duration_positive"
        ),
        CheckConstraint(
            "attempt_count >= 0",
            name="ck_recording_chunks_attempts_nonnegative",
        ),
        CheckConstraint(
            "(status = 'processing') = (lease_expires_at IS NOT NULL)",
            name="ck_recording_chunks_processing_lease",
        ),
        CheckConstraint(
            "status <> 'completed' OR transcript_text IS NOT NULL",
            name="ck_recording_chunks_completed_transcript",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid7
    )
    recording_id: Mapped[UUID] = mapped_column(
        ForeignKey("recordings.id"), nullable=False
    )
    sequence_number: Mapped[int] = mapped_column(nullable=False)
    device_type: Mapped[str] = mapped_column(Text, nullable=False)
    media_type: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    content_checksum: Mapped[str] = mapped_column(Text, nullable=False)
    duration_ms: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[RecordingChunkStatus] = mapped_column(
        Enum(
            RecordingChunkStatus,
            name="ck_recording_chunks_status",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda enum_type: [member.value for member in enum_type],
        ),
        nullable=False,
        server_default=RecordingChunkStatus.PENDING.value,
    )
    transcript_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcription_provider: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcription_model: Mapped[str | None] = mapped_column(Text, nullable=True)
    attempt_count: Mapped[int] = mapped_column(nullable=False, server_default=text("0"))
    # A pending chunk with no retry time is eligible immediately.
    next_attempt_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    lease_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
