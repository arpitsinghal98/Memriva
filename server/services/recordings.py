"""Coordinate recording operations for authenticated Memriva accounts."""

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from models import Recording
from repositories import create_recording


async def start_recording(
    session: AsyncSession,
    *,
    user_id: UUID,
    started_at: datetime,
    timezone: str,
    title: str | None,
) -> Recording:
    """Start a recording for the account resolved by the API."""
    recording = await create_recording(
        session,
        user_id=user_id,
        started_at=started_at,
        timezone=timezone,
        title=title,
    )
    await session.commit()
    return recording
