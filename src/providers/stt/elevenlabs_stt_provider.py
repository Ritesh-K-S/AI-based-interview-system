import httpx
from providers.stt.base import BaseSTTProvider
from config import get_settings


class ElevenLabsSTTProvider(BaseSTTProvider):
    """ElevenLabs Speech-to-Text Provider."""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.elevenlabs_api_key
        self.model_id = settings.elevenlabs_stt_model_id
        self.base_url = "https://api.elevenlabs.io/v1"

    async def transcribe(self, audio_bytes: bytes, audio_format: str = "webm") -> str:
        url = f"{self.base_url}/speech-to-text"

        headers = {
            "xi-api-key": self.api_key,
        }

        files = {
            "file": (f"audio.{audio_format}", audio_bytes, f"audio/{audio_format}"),
        }

        data = {
            "model_id": self.model_id,
            "language_code": "en",
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                url,
                headers=headers,
                files=files,
                data=data,
            )
            response.raise_for_status()
            result = response.json()
            return result.get("text", "")
