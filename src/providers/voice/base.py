from abc import ABC, abstractmethod


class BaseVoiceProvider(ABC):
    """Abstract base class for voice providers (TTS)."""

    @abstractmethod
    async def text_to_speech(self, text: str) -> bytes:
        """Convert text to speech audio bytes."""
        pass

    @abstractmethod
    async def get_audio_format(self) -> str:
        """Return the audio format (e.g., 'mp3', 'wav')."""
        pass
