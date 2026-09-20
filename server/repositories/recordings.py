"""Provide database operations for Memriva recordings."""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from models import Recording


async def create_recording(
    session: AsyncSession,
    user_id: UUID,
    timezone: str,
    transcription_provider: str,
    transcription_model_id: str,
) -> Recording:
    """Add a new recording to the current database transaction."""
    recording = Recording(
        user_id=user_id,
        timezone=timezone,
        transcription_provider=transcription_provider,
        transcription_model_id=transcription_model_id,
    )
    session.add(recording)
    await session.flush()
    return recording
