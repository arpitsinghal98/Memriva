"""Test persistence operations for Memriva recordings."""

from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from repositories.recordings import create_recording


@pytest.mark.anyio
async def test_create_recording_adds_and_flushes_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Stage a typed recording model and flush it in the caller's transaction."""
    session = AsyncSession()
    user_id = UUID("019970c2-b651-7000-8000-000000000001")
    flushed = False

    async def flush() -> None:
        nonlocal flushed
        flushed = True

    monkeypatch.setattr(session, "flush", flush)

    try:
        recording = await create_recording(
            session,
            user_id=user_id,
            timezone="America/Los_Angeles",
            transcription_provider="openrouter",
            transcription_model_id="qwen/qwen3-asr-1.7b",
        )

        assert recording.user_id == user_id
        assert recording.timezone == "America/Los_Angeles"
        assert recording.transcription_provider == "openrouter"
        assert recording.transcription_model_id == "qwen/qwen3-asr-1.7b"
        assert recording in session.new
        assert flushed is True
    finally:
        await session.close()
