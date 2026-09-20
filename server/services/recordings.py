"""Coordinate application workflows for Memriva recordings."""

from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy.ext.asyncio import AsyncSession

from models import Recording
from repositories import create_recording


class InvalidTimezoneError(ValueError):
    """Report that a recording timezone is not a recognized IANA identifier."""


async def start_recording(
    session: AsyncSession,
    user_id: UUID,
    timezone: str,
    transcription_provider: str,
    transcription_model_id: str,
) -> Recording:
    """Validate recording context and atomically create its database record."""
    try:
        ZoneInfo(timezone)
    except ZoneInfoNotFoundError as error:
        raise InvalidTimezoneError(f"Invalid IANA timezone: {timezone}") from error

    async with session.begin():
        return await create_recording(
            session,
            user_id=user_id,
            timezone=timezone,
            transcription_provider=transcription_provider,
            transcription_model_id=transcription_model_id,
        )
