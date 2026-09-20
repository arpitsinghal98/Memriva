"""Define metadata for audio chunks stored outside Postgres."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid7

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, MappedColumn

from models.base import Base


class DeviceType(StrEnum):
    """Identify the client device type that captured an audio chunk."""

    IPHONE = "iphone"


class RecordingChunk(Base):
    """Track one ordered audio object belonging to a recording."""

    __tablename__ = "recording_chunks"
    __table_args__ = (
        CheckConstraint(
            "sequence_number >= 0",
            name="ck_recording_chunks_sequence_number_nonnegative",
        ),
        CheckConstraint(
            "size_bytes > 0",
            name="ck_recording_chunks_size_bytes_positive",
        ),
        CheckConstraint(
            "duration_ms > 0",
            name="ck_recording_chunks_duration_ms_positive",
        ),
        UniqueConstraint(
            "recording_id",
            "sequence_number",
            name="uq_recording_chunks_recording_id_sequence_number",
        ),
        UniqueConstraint(
            "storage_key",
            name="uq_recording_chunks_storage_key",
        ),
    )

    id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )
    recording_id: Mapped[UUID] = MappedColumn[UUID](
        Uuid(as_uuid=True),
        ForeignKey("recordings.id", ondelete="CASCADE"),
        nullable=False,
    )
    sequence_number: Mapped[int] = MappedColumn[int](Integer, nullable=False)
    device_type: Mapped[DeviceType] = MappedColumn[DeviceType](
        Enum(
            DeviceType,
            name="recording_chunk_device_type",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            values_callable=lambda device_types: [
                device_type.value for device_type in device_types
            ],
        ),
        nullable=False,
    )
    media_type: Mapped[str] = MappedColumn[str](Text, nullable=False)
    storage_key: Mapped[str] = MappedColumn[str](Text, nullable=False)
    size_bytes: Mapped[int] = MappedColumn[int](BigInteger, nullable=False)
    duration_ms: Mapped[int] = MappedColumn[int](BigInteger, nullable=False)
    checksum_sha256: Mapped[str] = MappedColumn[str](Text, nullable=False)
    transcript_text: Mapped[str | None] = MappedColumn[str | None](
        Text,
        nullable=True,
    )
    uploaded_at: Mapped[datetime | None] = MappedColumn[datetime | None](
        DateTime(timezone=True),
        nullable=True,
    )
    transcribed_at: Mapped[datetime | None] = MappedColumn[datetime | None](
        DateTime(timezone=True),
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
