from abc import ABC, abstractmethod


class BaseSTTProvider(ABC):
    """Abstract base class for Speech-to-Text providers."""

    @abstractmethod
    async def transcribe(self, audio_bytes: bytes, audio_format: str = "webm") -> str:
        """Transcribe audio bytes to text."""
        pass
