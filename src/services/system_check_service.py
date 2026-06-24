import os
import uuid
import aiofiles
from config import get_settings
from services.db_service import DatabaseService


class SystemCheckService:
    """Service for handling system check operations."""

    def __init__(self):
        self.settings = get_settings()
        self.db = DatabaseService()

    def save_check_results(
        self, interview_id: int, camera_working: bool,
        microphone_working: bool, speaker_working: bool,
        face_detected: bool, brightness_ok: bool,
        practice_recording_done: bool
    ) -> bool:
        return self.db.save_system_check_result(
            interview_id=interview_id,
            camera_working=camera_working,
            microphone_working=microphone_working,
            speaker_working=speaker_working,
            face_detected=face_detected,
            brightness_ok=brightness_ok,
            practice_recording_done=practice_recording_done
        )

    async def save_practice_recording(self, interview_id: int, video_data: bytes) -> str:
        filename = f"practice_{interview_id}_{uuid.uuid4().hex[:8]}.webm"
        filepath = os.path.join(self.settings.resolved_upload_dir, "practice", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        async with aiofiles.open(filepath, "wb") as f:
            await f.write(video_data)

        return f"/uploads/practice/{filename}"
