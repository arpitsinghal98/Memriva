"""Test the OpenRouter transcription provider adapter."""

from base64 import b64encode
from typing import Never

import pytest
from openrouter.components import STTInputAudio, STTResponse
from pydantic import SecretStr

import transcription.providers.openrouter as openrouter_module
from transcription import (
    TranscriptionProviderName,
    TranscriptionRequest,
    TranscriptionResult,
)
from transcription.providers import (
    MissingOpenRouterApiKeyError,
    OpenRouterTranscriptionProvider,
    UnsupportedOpenRouterMediaTypeError,
)


class _SuccessfulSTTClient:
    """Record and answer one OpenRouter SDK transcription call."""

    def __init__(self, response: STTResponse) -> None:
        self.response = response
        self.input_audio: STTInputAudio | None = None
        self.model: str | None = None

    async def create_transcription_async(
        self,
        *,
        input_audio: STTInputAudio,
        model: str,
    ) -> STTResponse:
        """Retain the SDK arguments and return a deterministic response."""
        self.input_audio = input_audio
        self.model = model
        return self.response


class _FailingSTTClient:
    """Raise an upstream failure from the OpenRouter SDK boundary."""

    async def create_transcription_async(
        self,
        *,
        input_audio: STTInputAudio,
        model: str,
    ) -> Never:
        """Simulate an unavailable OpenRouter API."""
        raise RuntimeError("OpenRouter unavailable")


class _Client:
    """Provide a typed stand-in for the OpenRouter SDK client."""

    def __init__(self, stt: _SuccessfulSTTClient | _FailingSTTClient) -> None:
        self._stt = stt

    @property
    def stt(self) -> _SuccessfulSTTClient | _FailingSTTClient:
        """Return the configured speech-to-text test client."""
        return self._stt


@pytest.mark.parametrize("api_key", [None, SecretStr("")])
def test_provider_requires_non_empty_api_key(api_key: SecretStr | None) -> None:
    """Fail before constructing an SDK client when its secret is unavailable."""
    with pytest.raises(
        MissingOpenRouterApiKeyError,
        match="OPENROUTER_API_KEY is required",
    ):
        OpenRouterTranscriptionProvider.from_api_key(api_key)


def test_provider_builds_official_sdk_client_from_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Pass the unwrapped secret only to the official SDK constructor."""
    stt = _SuccessfulSTTClient(STTResponse(text=""))
    client = _Client(stt)
    received_api_key: str | None = None

    def create_client(*, api_key: str) -> _Client:
        nonlocal received_api_key
        received_api_key = api_key
        return client

    monkeypatch.setattr(openrouter_module, "OpenRouter", create_client)

    provider = OpenRouterTranscriptionProvider.from_api_key(
        SecretStr("test-openrouter-key")
    )

    assert provider.name is TranscriptionProviderName.OPENROUTER
    assert received_api_key == "test-openrouter-key"


@pytest.mark.anyio
async def test_provider_translates_request_to_openrouter_sdk() -> None:
    """Encode audio and translate its MIME type before calling OpenRouter."""
    stt = _SuccessfulSTTClient(STTResponse(text="Remember this", language="en"))
    provider = OpenRouterTranscriptionProvider(_Client(stt))
    request = TranscriptionRequest(
        audio=b"m4a-audio",
        media_type="audio/mp4; codecs=mp4a.40.2",
    )

    result = await provider.transcribe(
        request,
        model_id="qwen/qwen3-asr-1.7b",
    )

    assert result == TranscriptionResult(
        text="Remember this",
        detected_language_code="en",
    )
    assert stt.input_audio == STTInputAudio(
        data=b64encode(b"m4a-audio").decode("ascii"),
        format_="m4a",
    )
    assert stt.model == "qwen/qwen3-asr-1.7b"


@pytest.mark.anyio
async def test_provider_leaves_detected_language_empty_when_response_omits_it() -> None:
    """Avoid guessing a language when OpenRouter returns only transcript text."""
    stt = _SuccessfulSTTClient(STTResponse(text="नमस्ते"))
    provider = OpenRouterTranscriptionProvider(_Client(stt))

    result = await provider.transcribe(
        TranscriptionRequest(
            audio=b"wav-audio",
            media_type="audio/wav",
        ),
        model_id="qwen/qwen3-asr-1.7b",
    )

    assert result.detected_language_code is None


@pytest.mark.anyio
async def test_provider_rejects_unsupported_media_type_before_api_call() -> None:
    """Reject bytes OpenRouter cannot decode instead of spending an API call."""
    stt = _SuccessfulSTTClient(STTResponse(text=""))
    provider = OpenRouterTranscriptionProvider(_Client(stt))

    with pytest.raises(
        UnsupportedOpenRouterMediaTypeError,
        match="Unsupported OpenRouter audio media type: audio/unknown",
    ):
        await provider.transcribe(
            TranscriptionRequest(audio=b"audio", media_type="audio/unknown"),
            model_id="qwen/qwen3-asr-1.7b",
        )

    assert stt.input_audio is None


@pytest.mark.anyio
async def test_provider_propagates_openrouter_failure() -> None:
    """Expose official SDK failures unchanged for worker retry handling."""
    provider = OpenRouterTranscriptionProvider(_Client(_FailingSTTClient()))

    with pytest.raises(RuntimeError, match="OpenRouter unavailable"):
        await provider.transcribe(
            TranscriptionRequest(audio=b"audio", media_type="audio/webm"),
            model_id="qwen/qwen3-asr-1.7b",
        )
