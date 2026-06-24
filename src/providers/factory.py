"""Provider factory - creates provider instances based on .env configuration."""

from config import get_settings
from providers.voice.base import BaseVoiceProvider
from providers.llm.base import BaseLLMProvider
from providers.stt.base import BaseSTTProvider


def get_voice_provider() -> BaseVoiceProvider:
    settings = get_settings()
    provider = settings.voice_provider.lower()

    if provider == "elevenlabs":
        from providers.voice.elevenlabs_provider import ElevenLabsProvider
        return ElevenLabsProvider()
    else:
        raise ValueError(f"Unsupported voice provider: {provider}. Supported: elevenlabs")


def get_llm_provider() -> BaseLLMProvider:
    from providers.llm.azure_openai_provider import AzureOpenAIProvider
    return AzureOpenAIProvider()


def get_stt_provider() -> BaseSTTProvider:
    settings = get_settings()
    provider = settings.stt_provider.lower()

    if provider == "azure":
        from providers.stt.azure_stt_provider import AzureSTTProvider
        return AzureSTTProvider()
    elif provider == "elevenlabs":
        from providers.stt.elevenlabs_stt_provider import ElevenLabsSTTProvider
        return ElevenLabsSTTProvider()
    else:
        raise ValueError(f"Unsupported STT provider: {provider}. Supported: azure, elevenlabs")
