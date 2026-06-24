import base64
import cv2
import numpy as np
from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
from models.schemas import SystemCheckSubmit, SystemCheckResponse
from services.system_check_service import SystemCheckService

router = APIRouter()
system_check_service = SystemCheckService()

# Lazy-loaded face detector (shared across requests)
_face_detector = None


def _get_face_detector():
    global _face_detector
    if _face_detector is None:
        from services.proctoring_service import FACE_LANDMARKER_MODEL_PATH, FACE_LANDMARKER_MODEL_URL
        import mediapipe as mp
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
        import httpx

        # Ensure model is downloaded
        if not FACE_LANDMARKER_MODEL_PATH.exists():
            FACE_LANDMARKER_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
            with httpx.Client(timeout=60.0) as client:
                response = client.get(FACE_LANDMARKER_MODEL_URL)
                response.raise_for_status()
                FACE_LANDMARKER_MODEL_PATH.write_bytes(response.content)

        base_options = python.BaseOptions(
            model_asset_path=str(FACE_LANDMARKER_MODEL_PATH)
        )
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            num_faces=5,
            min_face_detection_confidence=0.35,
            min_face_presence_confidence=0.35,
        )
        _face_detector = vision.FaceLandmarker.create_from_options(options)
    return _face_detector


class FaceDetectRequest(BaseModel):
    image: str  # base64 encoded JPEG


class FaceDetectResponse(BaseModel):
    face_detected: bool
    face_count: int
    position: str
    instruction: str


@router.post("/detect-face", response_model=FaceDetectResponse)
async def detect_face(data: FaceDetectRequest):
    try:
        # Decode base64 image
        img_bytes = base64.b64decode(data.image)
        img_array = np.frombuffer(img_bytes, dtype=np.uint8)
        frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

        if frame is None:
            return FaceDetectResponse(
                face_detected=False, face_count=0,
                position="none", instruction="Failed to decode image."
            )

        import mediapipe as mp
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        detector = _get_face_detector()
        result = detector.detect(mp_image)
        faces = result.face_landmarks
        face_count = len(faces)

        if face_count == 0:
            return FaceDetectResponse(
                face_detected=False, face_count=0,
                position="none",
                instruction="No face detected. Please position your face in the frame."
            )

        if face_count > 1:
            return FaceDetectResponse(
                face_detected=True, face_count=face_count,
                position="multiple",
                instruction="Multiple faces detected. Only one person should be visible."
            )

        # Compute bounding box from landmarks (normalized 0-1 coords)
        landmarks = faces[0]
        xs = [lm.x for lm in landmarks]
        ys = [lm.y for lm in landmarks]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        face_cx = (min_x + max_x) / 2
        face_cy = (min_y + max_y) / 2
        face_w = max_x - min_x
        face_h = max_y - min_y
        face_area = face_w * face_h

        instructions = []
        if abs(face_cx - 0.5) > 0.18:
            instructions.append("Move left" if face_cx > 0.5 else "Move right")
        if abs(face_cy - 0.5) > 0.18:
            instructions.append("Move up" if face_cy > 0.5 else "Move down")
        if face_area < 0.02:
            instructions.append("Move closer to camera")
        elif face_area > 0.45:
            instructions.append("Move further from camera")

        if not instructions:
            return FaceDetectResponse(
                face_detected=True, face_count=1,
                position="centered",
                instruction="Perfect! Face is well positioned."
            )

        return FaceDetectResponse(
            face_detected=True, face_count=1,
            position="off-center",
            instruction=". ".join(instructions) + "."
        )

    except Exception as e:
        return FaceDetectResponse(
            face_detected=False, face_count=0,
            position="none", instruction=f"Detection error: {str(e)}"
        )


@router.post("/save-results", response_model=SystemCheckResponse)
async def save_system_check(data: SystemCheckSubmit):
    all_passed = system_check_service.save_check_results(
        interview_id=data.interview_id,
        camera_working=data.camera_working,
        microphone_working=data.microphone_working,
        speaker_working=data.speaker_working,
        face_detected=data.face_detected,
        brightness_ok=data.brightness_ok,
        practice_recording_done=data.practice_recording_done
    )
    return SystemCheckResponse(
        all_checks_passed=all_passed,
        message="All checks passed" if all_passed else "Some checks failed"
    )


@router.post("/upload-practice/{interview_id}")
async def upload_practice_recording(interview_id: int, video: UploadFile = File(...)):
    video_data = await video.read()
    url = await system_check_service.save_practice_recording(interview_id, video_data)
    return {"url": url, "message": "Practice recording uploaded"}
