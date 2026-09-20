"""Test routing requests to transcription provider adapters."""

from typing import Never

import pytest

from transcription import (
    DuplicateTranscriptionProviderError,
    TranscriptionProviderName,
    TranscriptionRequest,
    TranscriptionResult,
    TranscriptionRouter,
    UnsupportedTranscriptionProviderError,
)


class _SuccessfulProvider:
    """Record and successfully answer one test transcription request."""

    def __init__(self) -> None:
        self.received_request: TranscriptionRequest | None = None
        self.received_model_id: str | None = None

    @property
    def name(self) -> TranscriptionProviderName:
        """Register this adapter as OpenRouter."""
        return TranscriptionProviderName.OPENROUTER

    async def transcribe(
        self,
        request: TranscriptionRequest,
        *,
        model_id: str,
    ) -> TranscriptionResult:
        """Return a deterministic result and retain the received arguments."""
        self.received_request = request
        self.received_model_id = model_id
        return TranscriptionResult(
            text="A remembered thought",
            detected_language_code="en",
        )


class _FailingProvider:
    """Raise a provider failure for fail-loud routing tests."""

    @property
    def name(self) -> TranscriptionProviderName:
        """Register this adapter as OpenRouter."""
        return TranscriptionProviderName.OPENROUTER

    async def transcribe(
        self,
        request: TranscriptionRequest,
        *,
        model_id: str,
    ) -> Never:
        """Simulate an upstream provider outage."""
        raise RuntimeError("provider unavailable")


@pytest.mark.anyio
async def test_router_forwards_request_to_selected_provider() -> None:
    """Forward the exact request and model to the selected adapter."""
    provider = _SuccessfulProvider()
    router = TranscriptionRouter([provider])
    request = TranscriptionRequest(audio=b"audio-data", media_type="audio/mp4")

    result = await router.transcribe(
        TranscriptionProviderName.OPENROUTER,
        "qwen/qwen3-asr-1.7b",
        request,
    )

    assert result == TranscriptionResult(
        text="A remembered thought",
        detected_language_code="en",
    )
    assert provider.received_request is request
    assert provider.received_model_id == "qwen/qwen3-asr-1.7b"


def test_router_rejects_duplicate_provider_registration() -> None:
    """Fail during startup when two adapters claim the same provider name."""
    with pytest.raises(
        DuplicateTranscriptionProviderError,
        match="Duplicate transcription provider: openrouter",
    ):
        TranscriptionRouter([_SuccessfulProvider(), _SuccessfulProvider()])


@pytest.mark.anyio
async def test_router_rejects_provider_without_registered_adapter() -> None:
    """Fail explicitly when the selected provider has no adapter."""
    router = TranscriptionRouter([])
    request = TranscriptionRequest(audio=b"audio-data", media_type="audio/mp4")

    with pytest.raises(
        UnsupportedTranscriptionProviderError,
        match="Unsupported transcription provider: openrouter",
    ):
        await router.transcribe(
            TranscriptionProviderName.OPENROUTER,
            "qwen/qwen3-asr-1.7b",
            request,
        )


@pytest.mark.anyio
async def test_router_propagates_provider_failure() -> None:
    """Expose upstream failures without converting them into false success."""
    router = TranscriptionRouter([_FailingProvider()])
    request = TranscriptionRequest(audio=b"audio-data", media_type="audio/mp4")

    with pytest.raises(RuntimeError, match="provider unavailable"):
        await router.transcribe(
            TranscriptionProviderName.OPENROUTER,
            "qwen/qwen3-asr-1.7b",
            request,
        )
