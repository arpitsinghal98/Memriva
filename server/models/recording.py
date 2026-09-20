"""Define audio recordings and their processing lifecycle."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid7

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, Index, Text, Uuid, func
from sqlalchemy.orm import Mapped, MappedColumn

from models.base import Base


class RecordingStatus(StrEnum):
    """Represent every persisted stage of an audio recording's lifecycle."""

    RECORDING = "recording"
    FINALIZING = "finalizing"
    QUEUED = "queued"
    TRANSCRIBING = "transcribing"
    COMPLETED = "completed"
    FAILED = "failed"


class Recording(Base):
    """Track one user-owned audio recording and its generated transcript."""

    __tablename__ = "recordings"
    __table_args__ = (Index("ix_recordings_user_id", "user_id"),)

    id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )
    user_id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = MappedColumn[str](
        Text,
        nullable=False,
        default="Untitled recording",
        server_default="Untitled recording",
    )
    timezone: Mapped[str] = MappedColumn[str](Text, nullable=False)
    media_type: Mapped[str] = MappedColumn[str](Text, nullable=False)
    transcript_text: Mapped[str] = MappedColumn[str](
        Text,
        nullable=False,
        default="",
        server_default="",
    )
    language_code: Mapped[str | None] = MappedColumn[str | None](
        Text,
        nullable=True,
    )
    transcription_provider: Mapped[str] = MappedColumn[str](Text, nullable=False)
    transcription_model_id: Mapped[str] = MappedColumn[str](Text, nullable=False)
    status: Mapped[RecordingStatus] = MappedColumn[RecordingStatus](
        Enum(
            RecordingStatus,
            name="recording_status",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda statuses: [status.value for status in statuses],
        ),
        nullable=False,
        default=RecordingStatus.RECORDING,
        server_default=RecordingStatus.RECORDING.value,
    )
    started_at: Mapped[datetime] = MappedColumn[datetime](
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    stopped_at: Mapped[datetime | None] = MappedColumn[datetime | None](
        DateTime(timezone=True),
        nullable=True,
    )
    duration_ms: Mapped[int | None] = MappedColumn[int | None](
        BigInteger,
        nullable=True,
    )
    failure_reason: Mapped[str | None] = MappedColumn[str | None](
        Text,
        nullable=True,
    )
    created_at: Mapped[datetime] = MappedColumn[datetime](
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = MappedColumn[datetime](
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
