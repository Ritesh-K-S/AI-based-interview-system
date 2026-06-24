from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from models.schemas import (
    CandidateCreate, InterviewCreate, InterviewStart,
    AnswerSubmit, QuestionResponse, AnswerEvaluation
)
from services.interview_service import InterviewService
from services.otp_service import OTPService

router = APIRouter()
interview_service = InterviewService()
otp_service = OTPService()


class OTPRequest(BaseModel):
    token: str


class OTPVerify(BaseModel):
    email: str
    otp: str


@router.post("/validate-token")
async def validate_token(token: str):
    """Validate interview JWT token from the link sent to candidate. Sends OTP to candidate email."""
    result = interview_service.validate_interview_token(token)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid or expired interview token")
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    interview = result["interview"]

    # Send OTP to candidate email
    email_sent = otp_service.send_otp(
        email=interview["Email"],
        candidate_name=interview["FullName"],
        interview_id=interview["InterviewId"]
    )

    return {
        "requires_otp": True,
        "email_masked": _mask_email(interview["Email"]),
        "email": interview["Email"],
        "otp_sent": email_sent,
        "candidate_name": interview["FullName"],
        "interview_id": interview["InterviewId"]
    }


@router.post("/resend-otp")
async def resend_otp(data: OTPRequest):
    """Resend OTP for a given token. Generates a new OTP and sends via email."""
    result = interview_service.validate_interview_token(data.token)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid or expired interview token")
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    interview = result["interview"]

    # Invalidate old OTP and send new one
    otp_service.invalidate(interview["Email"])
    email_sent = otp_service.send_otp(
        email=interview["Email"],
        candidate_name=interview["FullName"],
        interview_id=interview["InterviewId"]
    )

    return {
        "otp_sent": email_sent,
        "email_masked": _mask_email(interview["Email"]),
        "message": "New OTP sent to your email"
    }


@router.post("/verify-otp")
async def verify_otp(data: OTPVerify):
    """Verify OTP entered by candidate. Returns full interview data on success."""
    result = otp_service.verify_otp(data.email, data.otp)

    if not result["verified"]:
        status_code = 400
        if result.get("max_attempts_exceeded") or result.get("expired"):
            status_code = 429  # Too many attempts
        raise HTTPException(status_code=status_code, detail=result["error"])

    # OTP verified — return full interview data
    interview = interview_service.get_interview(result["interview_id"])
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    return {
        "verified": True,
        "interview": interview
    }


def _mask_email(email: str) -> str:
    """Mask email for display: r***h@gmail.com"""
    parts = email.split("@")
    if len(parts) != 2:
        return email
    name = parts[0]
    if len(name) <= 2:
        masked = name[0] + "***"
    else:
        masked = name[0] + "***" + name[-1]
    return f"{masked}@{parts[1]}"


@router.post("/resume/{interview_id}")
async def resume_interview(interview_id: int):
    """Resume an interrupted interview."""
    result = interview_service.resume_interview(interview_id)
    if not result:
        raise HTTPException(status_code=400, detail="Cannot resume this interview")
    return result


@router.post("/candidate")
async def create_candidate(data: CandidateCreate):
    candidate_id = interview_service.create_candidate(
        full_name=data.full_name,
        email=data.email,
        phone=data.phone
    )
    if not candidate_id:
        raise HTTPException(status_code=500, detail="Failed to create candidate")
    return {"candidate_id": candidate_id}


@router.post("/create")
async def create_interview(data: InterviewCreate):
    result = interview_service.create_interview(
        candidate_id=data.candidate_id,
        job_role=data.job_role,
        total_questions=data.total_questions
    )
    return result


@router.get("/{interview_id}")
async def get_interview(interview_id: int):
    interview = interview_service.get_interview(interview_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    return interview


@router.post("/start")
async def start_interview(data: InterviewStart):
    success = interview_service.start_interview(data.interview_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to start interview")
    return {"status": "in_progress", "message": "Interview started"}


@router.post("/next-question/{interview_id}")
async def get_next_question(interview_id: int, previous_answer: str = None):
    try:
        result = await interview_service.generate_next_question(
            interview_id=interview_id,
            previous_answer=previous_answer
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/submit-answer")
async def submit_answer(data: AnswerSubmit):
    result = await interview_service.process_answer(
        interview_id=data.interview_id,
        question_index=data.question_index,
        answer_text=data.answer_text,
        answer_duration=data.answer_duration
    )
    return result


@router.post("/submit-answer-audio/{interview_id}/{question_index}")
async def submit_answer_audio(
    interview_id: int,
    question_index: int,
    audio: UploadFile = File(...)
):
    audio_data = await audio.read()

    # Transcribe and evaluate without saving audio file
    result = await interview_service.process_answer(
        interview_id=interview_id,
        question_index=question_index,
        audio_bytes=audio_data
    )

    return result


@router.post("/complete/{interview_id}")
async def complete_interview(interview_id: int):
    success = interview_service.complete_interview(interview_id)
    return {"status": "completed" if success else "failed"}


@router.post("/evaluate/{interview_id}")
async def evaluate_interview(interview_id: int):
    """Batch evaluate all unevaluated answers for a completed interview."""
    result = await interview_service.evaluate_all_answers(interview_id)
    return result


@router.post("/terminate/{interview_id}")
async def terminate_interview(interview_id: int, reason: str = "Maximum violations exceeded"):
    success = interview_service.terminate_interview(interview_id, reason)
    return {"status": "terminated" if success else "failed", "reason": reason}


@router.get("/report/{interview_id}")
async def get_report(interview_id: int):
    report = interview_service.get_report(interview_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
