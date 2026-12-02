"""Define version-one recording API contracts."""

from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import get_current_user_id
from database import get_database_session
from services import start_recording

router = APIRouter(prefix="/recordings", tags=["recordings"])


class RecordingRequest(BaseModel):
    """Accept capture metadata for a new recording session."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    timezone: str
    title: str | None = None

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        """Require an IANA timezone key such as America/Los_Angeles."""
        try:
            ZoneInfo(value)
        except (ValueError, ZoneInfoNotFoundError) as error:
            raise ValueError("Provide a valid IANA timezone name") from error
        return value


class RecordingResponse(BaseModel):
    """Return the ID needed to upload chunks to the recording."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    id: UUID


async def _get_start_request_time() -> datetime:
    """Capture the server time before resolving the recording owner."""
    return datetime.now(UTC)


@router.post(
    "",
    response_model=RecordingResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="startRecording",
    responses={status.HTTP_409_CONFLICT: {"description": "Memriva account required"}},
)
async def create_recording_session(
    request: RecordingRequest,
    started_at: Annotated[datetime, Depends(_get_start_request_time)],
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    session: Annotated[AsyncSession, Depends(get_database_session)],
) -> RecordingResponse:
    """Start a session for the verified account and return its recording ID."""
    recording = await start_recording(
        session,
        user_id=user_id,
        started_at=started_at,
        timezone=request.timezone,
        title=request.title,
    )
    return RecordingResponse(id=recording.id)
