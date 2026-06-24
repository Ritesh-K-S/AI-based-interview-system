import os
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache

BASE_DIR = Path(__file__).resolve().parent.parent  # project root
SRC_DIR = Path(__file__).resolve().parent           # src/ folder


class Settings(BaseSettings):
    # Application
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    frontend_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:8000,http://127.0.0.1:8000"

    # Database
    db_driver: str = "ODBC Driver 17 for SQL Server"
    db_server: str = "localhost"
    db_name: str = "InterviewSystem"
    db_username: str = "sa"
    db_password: str = ""
    db_trusted_connection: str = "no"

    # Azure OpenAI
    azure_openai_api_key: str = ""
    azure_openai_endpoint: str = ""
    azure_openai_api_version: str = "2024-02-15-preview"
    azure_openai_deployment_name: str = "gpt-4"
    azure_openai_model: str = "gpt-4"

    # Voice Provider
    voice_provider: str = "elevenlabs"

    # ElevenLabs
    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = "21m00Tcm4TlvDq8ikWAM"
    elevenlabs_model_id: str = "eleven_monolingual_v1"

    # STT Provider
    stt_provider: str = "elevenlabs"
    azure_speech_key: str = ""
    azure_speech_region: str = "eastus"
    whisper_model_size: str = "base"
    elevenlabs_stt_model_id: str = "scribe_v1"

    # JWT
    jwt_secret_key: str = "change-this-secret-in-production"
    jwt_algorithm: str = "HS256"
    jwt_admin_token_expire_hours: int = 24
    interview_token_expire_hours: int = 48

    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "noreply@yourdomain.com"
    smtp_from_name: str = "AI Interview System"
    smtp_use_tls: bool = True

    # OTP
    otp_expire_minutes: int = 5
    otp_max_attempts: int = 3
    otp_length: int = 6

    # Proctoring
    yolo_model_path: str = "ml_models/yolov8n.pt"
    proctoring_frame_interval: int = 2
    max_violations_allowed: int = 5

    # Storage
    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 100

    # Interview
    max_interview_duration_minutes: int = 45
    max_questions: int = 5
    answer_time_limit_seconds: int = 120
    silence_timeout_seconds: int = 3
    questions_per_job: int = 5
    follow_up_questions_per_main: int = 1

    @property
    def db_connection_string(self) -> str:
        if self.db_trusted_connection.lower() == "yes":
            return (
                f"DRIVER={{{self.db_driver}}};"
                f"SERVER={self.db_server};"
                f"DATABASE={self.db_name};"
                f"Trusted_Connection=yes;"
            )
        return (
            f"DRIVER={{{self.db_driver}}};"
            f"SERVER={self.db_server};"
            f"DATABASE={self.db_name};"
            f"UID={self.db_username};"
            f"PWD={self.db_password};"
        )

    @property
    def cors_origin_list(self) -> list:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def resolved_upload_dir(self) -> str:
        """Resolve upload_dir relative to project root."""
        if os.path.isabs(self.upload_dir):
            return self.upload_dir
        return str(BASE_DIR / self.upload_dir)

    class Config:
        env_file = str(BASE_DIR / ".env")
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
