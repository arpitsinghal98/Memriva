"""Expose provider-independent transcription contracts and routing."""

from transcription.contracts import (
    TranscriptionProvider,
    TranscriptionProviderName,
    TranscriptionRequest,
    TranscriptionResult,
)
from transcription.router import (
    DuplicateTranscriptionProviderError,
    TranscriptionRouter,
    UnsupportedTranscriptionProviderError,
)

__all__ = [
    "DuplicateTranscriptionProviderError",
    "TranscriptionProvider",
    "TranscriptionProviderName",
    "TranscriptionRequest",
    "TranscriptionResult",
    "TranscriptionRouter",
    "UnsupportedTranscriptionProviderError",
]
