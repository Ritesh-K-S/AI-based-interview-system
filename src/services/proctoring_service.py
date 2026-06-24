import os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from ultralytics import YOLO
from concurrent.futures import ThreadPoolExecutor
from typing import Tuple
from pathlib import Path
import httpx
from config import get_settings

FACE_LANDMARKER_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task"
FACE_LANDMARKER_MODEL_PATH = Path(__file__).parent.parent / "ml_models" / "face_landmarker.task"


class ProctoringService:
    """
    Unified proctoring service that handles all detection tasks.
    Each method handles one specific detection, and process_frame
    runs them all in parallel using a thread pool.
    """

    def __init__(self):
        settings = get_settings()

        # YOLO model for person and phone detection (resolve relative to src/)
        model_path = settings.yolo_model_path
        if not os.path.isabs(model_path):
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), model_path)
        self.yolo_model = YOLO(model_path)

        # Download face landmarker model if not present
        self._ensure_face_landmarker_model()

        # MediaPipe Face Landmarker (new tasks API)
        base_options = python.BaseOptions(
            model_asset_path=str(FACE_LANDMARKER_MODEL_PATH)
        )
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            num_faces=5,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
        )
        self.face_landmarker = vision.FaceLandmarker.create_from_options(options)

        # Thread pool for parallel processing
        self.executor = ThreadPoolExecutor(max_workers=4)

        # YOLO class IDs
        self.PERSON_CLASS_ID = 0
        self.PHONE_CLASS_ID = 67  # cell phone in COCO dataset

    def _ensure_face_landmarker_model(self):
        """Download face landmarker model if not present."""
        if FACE_LANDMARKER_MODEL_PATH.exists():
            return
        FACE_LANDMARKER_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading face_landmarker.task model...")
        with httpx.Client(timeout=60.0) as client:
            response = client.get(FACE_LANDMARKER_MODEL_URL)
            response.raise_for_status()
            FACE_LANDMARKER_MODEL_PATH.write_bytes(response.content)
        print("Face landmarker model downloaded.")

    def process_frame(self, frame: np.ndarray) -> dict:
        """
        Process a single frame and return all proctoring results.
        Runs detections in parallel for performance.
        """
        futures = {
            "yolo": self.executor.submit(self._detect_yolo, frame),
            "face": self.executor.submit(self._detect_face_mesh, frame),
            "brightness": self.executor.submit(self._detect_brightness, frame),
        }

        # Collect results
        yolo_result = futures["yolo"].result()
        face_result = futures["face"].result()
        brightness_result = futures["brightness"].result()

        violations = []

        # Analyze results
        if not face_result["face_detected"]:
            violations.append({"type": "face_missing", "severity": "high", "description": "No face detected in frame"})

        if face_result["face_count"] > 1:
            violations.append({"type": "multiple_persons", "severity": "critical", "description": f"{face_result['face_count']} faces detected"})

        if yolo_result["phone_detected"]:
            violations.append({"type": "phone_detected", "severity": "critical", "description": "Mobile phone detected"})

        if yolo_result["person_count"] > 1:
            violations.append({"type": "multiple_persons", "severity": "critical", "description": f"{yolo_result['person_count']} persons detected"})

        if face_result["face_covered"]:
            violations.append({"type": "face_covered", "severity": "high", "description": "Face appears to be covered"})

        if not face_result["head_pose_ok"]:
            violations.append({"type": "head_pose_violation", "severity": "medium", "description": "Head turned away from screen"})

        if not face_result["eye_gaze_ok"]:
            violations.append({"type": "gaze_away", "severity": "medium", "description": "Eyes looking away from screen"})

        if not brightness_result["brightness_ok"]:
            violations.append({"type": "brightness_low", "severity": "low", "description": "Room brightness is too low"})

        return {
            "face_detected": face_result["face_detected"],
            "face_count": face_result["face_count"],
            "person_count": yolo_result["person_count"],
            "phone_detected": yolo_result["phone_detected"],
            "face_covered": face_result["face_covered"],
            "head_pose_ok": face_result["head_pose_ok"],
            "eye_gaze_ok": face_result["eye_gaze_ok"],
            "brightness_ok": brightness_result["brightness_ok"],
            "brightness_value": brightness_result["brightness_value"],
            "violations": violations
        }

    def _detect_yolo(self, frame: np.ndarray) -> dict:
        """Detect persons and phones using YOLO."""
        results = self.yolo_model(frame, verbose=False, conf=0.5)

        person_count = 0
        phone_detected = False

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                if class_id == self.PERSON_CLASS_ID:
                    person_count += 1
                elif class_id == self.PHONE_CLASS_ID:
                    phone_detected = True

        return {
            "person_count": person_count,
            "phone_detected": phone_detected
        }

    def _detect_face_mesh(self, frame: np.ndarray) -> dict:
        """Detect face, head pose, eye gaze, and face coverage using MediaPipe."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        results = self.face_landmarker.detect(mp_image)

        face_detected = False
        face_count = 0
        face_covered = False
        head_pose_ok = True
        eye_gaze_ok = True

        if results.face_landmarks:
            face_count = len(results.face_landmarks)
            face_detected = face_count > 0

            if face_count > 0:
                landmarks = results.face_landmarks[0]
                h, w, _ = frame.shape

                # Head pose estimation using nose tip and chin
                nose_tip = landmarks[1]
                chin = landmarks[152]
                left_eye = landmarks[33]
                right_eye = landmarks[263]
                forehead = landmarks[10]

                # Check head pose - horizontal turn
                nose_x = nose_tip.x
                face_center_x = (left_eye.x + right_eye.x) / 2
                horizontal_offset = abs(nose_x - face_center_x)

                if horizontal_offset > 0.04:
                    head_pose_ok = False

                # Check head pose - vertical tilt
                if nose_tip.y < forehead.y or nose_tip.y > chin.y:
                    head_pose_ok = False

                # Eye gaze estimation
                # Left eye iris landmarks (468-472)
                # Right eye iris landmarks (473-477)
                left_iris = landmarks[468]
                right_iris = landmarks[473]
                left_eye_inner = landmarks[133]
                left_eye_outer = landmarks[33]
                right_eye_inner = landmarks[362]
                right_eye_outer = landmarks[263]

                # Check if iris is centered in eye
                left_eye_center_x = (left_eye_inner.x + left_eye_outer.x) / 2
                right_eye_center_x = (right_eye_inner.x + right_eye_outer.x) / 2

                left_gaze_offset = abs(left_iris.x - left_eye_center_x)
                right_gaze_offset = abs(right_iris.x - right_eye_center_x)

                if left_gaze_offset > 0.015 or right_gaze_offset > 0.015:
                    eye_gaze_ok = False

                # Face covered detection - check if key landmarks have low visibility
                key_landmarks = [1, 33, 263, 61, 291, 199]  # nose, eyes, mouth corners
                low_visibility_count = sum(
                    1 for idx in key_landmarks
                    if landmarks[idx].visibility and landmarks[idx].visibility < 0.5
                )
                if low_visibility_count >= 3:
                    face_covered = True

        return {
            "face_detected": face_detected,
            "face_count": face_count,
            "face_covered": face_covered,
            "head_pose_ok": head_pose_ok,
            "eye_gaze_ok": eye_gaze_ok
        }

    def _detect_brightness(self, frame: np.ndarray) -> dict:
        """Detect frame brightness level."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray))

        return {
            "brightness_ok": bool(40 < brightness < 220),
            "brightness_value": brightness
        }

    def cleanup(self):
        """Clean up resources."""
        self.executor.shutdown(wait=False)
