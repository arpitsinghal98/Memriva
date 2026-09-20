"""Route transcription requests to registered provider adapters."""

from collections.abc import Sequence

from transcription.contracts import (
    TranscriptionProvider,
    TranscriptionProviderName,
    TranscriptionRequest,
    TranscriptionResult,
)


class DuplicateTranscriptionProviderError(ValueError):
    """Report two adapters registered under the same provider name."""


class UnsupportedTranscriptionProviderError(LookupError):
    """Report that no adapter is registered for the requested provider."""


class TranscriptionRouter:
    """Select a registered provider and forward transcription requests."""

    def __init__(self, providers: Sequence[TranscriptionProvider]) -> None:
        """Register each provider exactly once."""
        self._providers: dict[TranscriptionProviderName, TranscriptionProvider] = {}

        for provider in providers:
            if provider.name in self._providers:
                raise DuplicateTranscriptionProviderError(
                    f"Duplicate transcription provider: {provider.name}"
                )
            self._providers[provider.name] = provider

    async def transcribe(
        self,
        provider_name: TranscriptionProviderName,
        model_id: str,
        request: TranscriptionRequest,
    ) -> TranscriptionResult:
        """Delegate a request to the selected provider without hiding failures."""
        provider = self._providers.get(provider_name)
        if provider is None:
            raise UnsupportedTranscriptionProviderError(
                f"Unsupported transcription provider: {provider_name}"
            )

        return await provider.transcribe(request, model_id=model_id)
