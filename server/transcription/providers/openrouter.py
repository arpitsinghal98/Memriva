"""Implement speech-to-text through OpenRouter's official Python SDK."""

from base64 import b64encode
from typing import Literal, Protocol, Self

from openrouter import OpenRouter
from openrouter.components import STTInputAudio, STTResponse
from pydantic import SecretStr

from transcription.contracts import (
    TranscriptionProviderName,
    TranscriptionRequest,
    TranscriptionResult,
)

type OpenRouterAudioFormat = Literal[
    "wav",
    "mp3",
    "flac",
    "m4a",
    "ogg",
    "webm",
    "aac",
]

_AUDIO_FORMAT_BY_MEDIA_TYPE: dict[str, OpenRouterAudioFormat] = {
    "audio/aac": "aac",
    "audio/flac": "flac",
    "audio/m4a": "m4a",
    "audio/mp3": "mp3",
    "audio/mp4": "m4a",
    "audio/mpeg": "mp3",
    "audio/ogg": "ogg",
    "audio/vnd.wave": "wav",
    "audio/wav": "wav",
    "audio/wave": "wav",
    "audio/webm": "webm",
    "audio/x-aac": "aac",
    "audio/x-flac": "flac",
    "audio/x-m4a": "m4a",
    "audio/x-pn-wav": "wav",
    "audio/x-wav": "wav",
}


class MissingOpenRouterApiKeyError(ValueError):
    """Report that OpenRouter was selected without its required API key."""


class UnsupportedOpenRouterMediaTypeError(ValueError):
    """Report audio that OpenRouter cannot accept without normalization."""


class _OpenRouterSTTClient(Protocol):
    """Describe the OpenRouter SDK operation used by this adapter."""

    async def create_transcription_async(
        self,
        *,
        input_audio: STTInputAudio,
        model: str,
    ) -> STTResponse:
        """Submit one transcription request."""
        ...


class _OpenRouterClient(Protocol):
    """Describe the portion of the OpenRouter SDK owned by this adapter."""

    @property
    def stt(self) -> _OpenRouterSTTClient:
        """Return the SDK's speech-to-text client."""
        ...


class OpenRouterTranscriptionProvider:
    """Translate Memriva transcription requests into OpenRouter STT calls."""

    def __init__(self, client: _OpenRouterClient) -> None:
        """Use an initialized OpenRouter client for all requests."""
        self._client = client

    @classmethod
    def from_api_key(cls, api_key: SecretStr | None) -> Self:
        """Create an adapter and fail immediately when its secret is unavailable."""
        if api_key is None or not api_key.get_secret_value():
            raise MissingOpenRouterApiKeyError("OPENROUTER_API_KEY is required")

        return cls(OpenRouter(api_key=api_key.get_secret_value()))

    @property
    def name(self) -> TranscriptionProviderName:
        """Register this adapter under OpenRouter's provider name."""
        return TranscriptionProviderName.OPENROUTER

    async def transcribe(
        self,
        request: TranscriptionRequest,
        *,
        model_id: str,
    ) -> TranscriptionResult:
        """Transcribe one supported audio chunk through OpenRouter."""
        media_type = request.media_type.partition(";")[0].strip().lower()
        audio_format = _AUDIO_FORMAT_BY_MEDIA_TYPE.get(media_type)
        if audio_format is None:
            raise UnsupportedOpenRouterMediaTypeError(
                f"Unsupported OpenRouter audio media type: {request.media_type}"
            )

        response = await self._client.stt.create_transcription_async(
            input_audio=STTInputAudio(
                data=b64encode(request.audio).decode("ascii"),
                format_=audio_format,
            ),
            model=model_id,
        )

        return TranscriptionResult(
            text=response.text,
            detected_language_code=response.language,
        )
