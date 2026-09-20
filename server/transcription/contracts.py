"""Define the shared contract implemented by transcription providers."""

from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict


class TranscriptionProviderName(StrEnum):
    """Identify every transcription provider supported by the backend."""

    OPENROUTER = "openrouter"


class TranscriptionRequest(BaseModel):
    """Carry one audio chunk to a transcription provider."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    audio: bytes
    media_type: str


class TranscriptionResult(BaseModel):
    """Represent provider-independent transcription output."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    text: str
    detected_language_code: str | None = None


class TranscriptionProvider(Protocol):
    """Describe the behavior required from every provider adapter."""

    @property
    def name(self) -> TranscriptionProviderName:
        """Return the provider name registered with the router."""
        ...

    async def transcribe(
        self,
        request: TranscriptionRequest,
        *,
        model_id: str,
    ) -> TranscriptionResult:
        """Transcribe one audio chunk with the requested provider model."""
        ...
