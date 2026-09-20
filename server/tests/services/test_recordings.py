"""Test application workflows for Memriva recordings."""

from typing import Never
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

import services.recordings as recordings_service
from models import Recording
from services.recordings import InvalidTimezoneError, start_recording


@pytest.mark.anyio
async def test_start_recording_creates_recording_in_transaction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Create a recording only after accepting its IANA timezone."""
    session = AsyncSession()
    user_id = UUID("019970c2-b651-7000-8000-000000000001")
    expected_recording = Recording(
        user_id=user_id,
        timezone="America/Los_Angeles",
        transcription_provider="openrouter",
        transcription_model_id="qwen/qwen3-asr-1.7b",
    )

    async def create_expected_recording(
        received_session: AsyncSession,
        user_id: UUID,
        timezone: str,
        transcription_provider: str,
        transcription_model_id: str,
    ) -> Recording:
        assert received_session is session
        assert user_id == expected_recording.user_id
        assert timezone == "America/Los_Angeles"
        assert transcription_provider == "openrouter"
        assert transcription_model_id == "qwen/qwen3-asr-1.7b"
        return expected_recording

    monkeypatch.setattr(
        recordings_service,
        "create_recording",
        create_expected_recording,
    )

    try:
        recording = await start_recording(
            session,
            user_id=user_id,
            timezone="America/Los_Angeles",
            transcription_provider="openrouter",
            transcription_model_id="qwen/qwen3-asr-1.7b",
        )
    finally:
        await session.close()

    assert recording is expected_recording
    assert session.in_transaction() is False


@pytest.mark.anyio
async def test_start_recording_rejects_invalid_timezone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reject an unknown timezone before starting a transaction."""
    session = AsyncSession()

    async def create_unexpected_recording(
        received_session: AsyncSession,
        user_id: UUID,
        timezone: str,
        transcription_provider: str,
        transcription_model_id: str,
    ) -> Never:
        raise AssertionError("An invalid timezone must not create a recording.")

    monkeypatch.setattr(
        recordings_service,
        "create_recording",
        create_unexpected_recording,
    )

    try:
        with pytest.raises(
            InvalidTimezoneError,
            match="Invalid IANA timezone: Mars/Olympus_Mons",
        ):
            await start_recording(
                session,
                user_id=UUID("019970c2-b651-7000-8000-000000000001"),
                timezone="Mars/Olympus_Mons",
                transcription_provider="openrouter",
                transcription_model_id="qwen/qwen3-asr-1.7b",
            )
    finally:
        await session.close()

    assert session.in_transaction() is False


@pytest.mark.anyio
async def test_start_recording_propagates_persistence_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Roll back and fail loudly when recording persistence fails."""
    session = AsyncSession()

    async def fail_recording_creation(
        received_session: AsyncSession,
        user_id: UUID,
        timezone: str,
        transcription_provider: str,
        transcription_model_id: str,
    ) -> Never:
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(
        recordings_service,
        "create_recording",
        fail_recording_creation,
    )

    try:
        with pytest.raises(RuntimeError, match="database unavailable"):
            await start_recording(
                session,
                user_id=UUID("019970c2-b651-7000-8000-000000000001"),
                timezone="Asia/Kolkata",
                transcription_provider="openrouter",
                transcription_model_id="qwen/qwen3-asr-1.7b",
            )
    finally:
        await session.close()

    assert session.in_transaction() is False
