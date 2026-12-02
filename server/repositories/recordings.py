"""Provide database operations for recording sessions."""

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from models import Recording, RecordingStatus


async def create_recording(
    session: AsyncSession,
    *,
    user_id: UUID,
    started_at: datetime,
    timezone: str,
    title: str | None,
) -> Recording:
    """Insert an open recording within the caller's transaction."""
    recording = Recording(
        user_id=user_id,
        started_at=started_at,
        timezone=timezone,
        title=title,
        status=RecordingStatus.RECORDING,
    )
    session.add(recording)
    await session.flush()
    return recording
