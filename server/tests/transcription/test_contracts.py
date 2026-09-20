"""Test provider-independent transcription contracts."""

import pytest
from pydantic import ValidationError

from transcription import TranscriptionRequest, TranscriptionResult


def test_transcription_contracts_preserve_typed_values() -> None:
    """Keep validated provider input and output immutable and unchanged."""
    request = TranscriptionRequest(
        audio=b"audio-data",
        media_type="audio/mp4",
    )
    result = TranscriptionResult(text="Hello", detected_language_code="en")

    assert request.audio == b"audio-data"
    assert request.media_type == "audio/mp4"
    assert result.text == "Hello"
    assert result.detected_language_code == "en"


def test_transcription_request_rejects_incorrect_runtime_types() -> None:
    """Reject malformed values instead of coercing them at provider boundaries."""
    with pytest.raises(ValidationError):
        TranscriptionRequest.model_validate(
            {"audio": "not-bytes", "media_type": "audio/mp4"}
        )
