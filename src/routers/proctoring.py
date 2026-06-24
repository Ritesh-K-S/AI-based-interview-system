import base64
import cv2
import numpy as np
from fastapi import APIRouter, UploadFile, File, Form
from models.schemas import ProctoringEventCreate, ProctoringResult
from services.proctoring_service import ProctoringService
from services.db_service import DatabaseService
from config import get_settings

router = APIRouter()
proctoring_service = ProctoringService()
db_service = DatabaseService()
settings = get_settings()


@router.post("/analyze-frame", response_model=ProctoringResult)
async def analyze_frame(
    interview_id: int = Form(...),
    frame: UploadFile = File(...)
):
    """Analyze a single frame for proctoring violations."""
    frame_data = await frame.read()

    # Decode image
    nparr = np.frombuffer(frame_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return ProctoringResult()

    # Process frame
    result = proctoring_service.process_frame(img)

    # Save violations to DB
    for violation in result["violations"]:
        violation_count = db_service.save_proctoring_event(
            interview_id=interview_id,
            event_type=violation["type"],
            severity=violation["severity"],
            description=violation["description"]
        )

        # Check if max violations exceeded
        if violation_count >= settings.max_violations_allowed:
            db_service.update_interview_status(
                interview_id, "terminated",
                is_terminated=True,
                termination_reason="Maximum proctoring violations exceeded"
            )

    return ProctoringResult(
        face_detected=result["face_detected"],
        face_count=result["face_count"],
        person_count=result["person_count"],
        phone_detected=result["phone_detected"],
        face_covered=result["face_covered"],
        head_pose_ok=result["head_pose_ok"],
        eye_gaze_ok=result["eye_gaze_ok"],
        brightness_ok=result["brightness_ok"],
        violations=[v["description"] for v in result["violations"]]
    )


@router.post("/analyze-frame-base64")
async def analyze_frame_base64(
    interview_id: int = Form(...),
    frame_base64: str = Form(...)
):
    """Analyze a base64 encoded frame (for WebSocket fallback)."""
    # Decode base64
    frame_data = base64.b64decode(frame_base64)
    nparr = np.frombuffer(frame_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return {"error": "Invalid frame data"}

    result = proctoring_service.process_frame(img)

    # Save violations
    for violation in result["violations"]:
        db_service.save_proctoring_event(
            interview_id=interview_id,
            event_type=violation["type"],
            severity=violation["severity"],
            description=violation["description"]
        )

    return result


@router.post("/event")
async def log_proctoring_event(data: ProctoringEventCreate):
    """Log a proctoring event from the frontend (e.g., tab switch)."""
    violation_count = db_service.save_proctoring_event(
        interview_id=data.interview_id,
        event_type=data.event_type,
        severity=data.severity,
        description=data.description
    )
    return {
        "violation_count": violation_count,
        "terminated": violation_count >= settings.max_violations_allowed
    }
