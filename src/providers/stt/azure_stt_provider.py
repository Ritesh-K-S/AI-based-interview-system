import httpx
from providers.stt.base import BaseSTTProvider
from config import get_settings


class AzureSTTProvider(BaseSTTProvider):
    """Azure Speech-to-Text Provider."""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.azure_speech_key
        self.region = settings.azure_speech_region
        self.endpoint = f"https://{self.region}.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1"

    async def transcribe(self, audio_bytes: bytes, audio_format: str = "webm") -> str:
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
            "Content-Type": f"audio/{audio_format}; codecs=opus",
            "Accept": "application/json"
        }

        params = {
            "language": "en-US",
            "format": "detailed"
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.endpoint,
                headers=headers,
                params=params,
                content=audio_bytes
            )
            response.raise_for_status()
            result = response.json()

            if result.get("RecognitionStatus") == "Success":
                return result.get("DisplayText", "")
            return ""
