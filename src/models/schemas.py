from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ============================================
# Enums
# ============================================

class InterviewStatus(str, Enum):
    PENDING = "pending"
    SYSTEM_CHECK = "system_check"
    IN_PROGRESS = "in_progress"
    INTERRUPTED = "interrupted"
    COMPLETED = "completed"
    TERMINATED = "terminated"
    DEFERRED = "deferred"


class EventSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ProctoringEventType(str, Enum):
    FACE_MISSING = "face_missing"
    MULTIPLE_PERSONS = "multiple_persons"
    PHONE_DETECTED = "phone_detected"
    TAB_SWITCH = "tab_switch"
    FACE_COVERED = "face_covered"
    GAZE_AWAY = "gaze_away"
    HEAD_POSE_VIOLATION = "head_pose_violation"
    BRIGHTNESS_LOW = "brightness_low"
    FULLSCREEN_EXIT = "fullscreen_exit"


class JobStatus(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    FILLED = "filled"
    ON_HOLD = "on_hold"


# ============================================
# Auth Models
# ============================================

class AdminLogin(BaseModel):
    username: str
    password: str


class AdminTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    admin_id: int
    username: str
    full_name: str
    role: str = "admin"


class AdminCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    role_id: int = 2  # default: admin


# ============================================
# Job Position Models
# ============================================

class JobPositionCreate(BaseModel):
    title: str
    description: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    experience_min_years: int = 0
    experience_max_years: int = 99
    required_skills: Optional[str] = None
    total_openings: int = 1


class JobPositionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    experience_min_years: Optional[int] = None
    experience_max_years: Optional[int] = None
    required_skills: Optional[str] = None
    status: Optional[JobStatus] = None
    total_openings: Optional[int] = None


# ============================================
# Request Models
# ============================================

class CandidateCreate(BaseModel):
    full_name: str
    email: str
    phone: Optional[str] = None


class InterviewCreate(BaseModel):
    candidate_id: int
    job_id: int
    total_questions: int = 5


class InterviewStart(BaseModel):
    interview_id: int


class AnswerSubmit(BaseModel):
    interview_id: int
    question_index: int
    answer_text: str
    answer_duration: Optional[int] = None


class SystemCheckSubmit(BaseModel):
    interview_id: int
    camera_working: bool
    microphone_working: bool
    speaker_working: bool
    face_detected: bool
    brightness_ok: bool
    practice_recording_done: bool


class ProctoringEventCreate(BaseModel):
    interview_id: int
    event_type: ProctoringEventType
    severity: EventSeverity
    description: Optional[str] = None


# ============================================
# Response Models
# ============================================

class InterviewResponse(BaseModel):
    interview_id: int
    status: str
    job_role: str
    total_questions: int
    current_question_index: int
    candidate_name: Optional[str] = None


class QuestionResponse(BaseModel):
    question_index: int
    question_text: str
    audio_url: Optional[str] = None


class AnswerEvaluation(BaseModel):
    score: float
    feedback: str
    next_question: Optional[QuestionResponse] = None
    is_complete: bool = False


class ProctoringResult(BaseModel):
    face_detected: bool = False
    face_count: int = 0
    person_count: int = 0
    phone_detected: bool = False
    face_covered: bool = False
    head_pose_ok: bool = True
    eye_gaze_ok: bool = True
    brightness_ok: bool = True
    violations: List[str] = []


class SystemCheckResponse(BaseModel):
    all_checks_passed: bool
    message: str
