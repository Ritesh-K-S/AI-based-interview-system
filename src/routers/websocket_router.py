import json
import base64
import asyncio
import cv2
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.proctoring_service import ProctoringService
from services.interview_service import InterviewService
from services.db_service import DatabaseService
from config import get_settings


def _sanitize(obj):
    """Convert numpy types to Python native types for JSON serialization."""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    return obj

router = APIRouter()
settings = get_settings()

# Shared service instances
proctoring_service = ProctoringService()
interview_service = InterviewService()
db_service = DatabaseService()

# Active connections
active_connections: dict = {}


@router.websocket("/ws/interview/{interview_id}")
async def interview_websocket(websocket: WebSocket, interview_id: int):
    """
    Main WebSocket endpoint for real-time interview communication.
    
    Message types from client:
    - {"type": "frame", "data": "<base64_frame>"}  -> Proctoring frame
    - {"type": "audio", "data": "<base64_audio>", "question_index": N} -> Answer audio
    - {"type": "tab_switch", "hidden": true/false}  -> Tab visibility
    - {"type": "start_interview"}  -> Start the interview
    - {"type": "next_question", "previous_answer": "..."}  -> Get next question
    
    Message types to client:
    - {"type": "proctoring_result", "data": {...}}
    - {"type": "question", "data": {...}}
    - {"type": "evaluation", "data": {...}}
    - {"type": "violation_warning", "count": N, "max": M}
    - {"type": "interview_terminated", "reason": "..."}
    - {"type": "interview_complete"}
    - {"type": "error", "message": "..."}
    """
    await websocket.accept()
    active_connections[interview_id] = websocket

    # Frame processing counter (process every Nth frame)
    frame_counter = 0
    frame_interval = settings.proctoring_frame_interval

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            msg_type = message.get("type")

            if msg_type == "frame":
                frame_counter += 1
                if frame_counter % frame_interval != 0:
                    continue

                # Process frame for proctoring (log violations but never terminate)
                frame_b64 = message.get("data", "")
                if frame_b64:
                    result = await _process_proctoring_frame(
                        interview_id, frame_b64
                    )
                    await websocket.send_json({
                        "type": "proctoring_result",
                        "data": _sanitize(result)
                    })

            elif msg_type == "tab_switch":
                hidden = message.get("hidden", False)
                if hidden:
                    violation_count = db_service.save_proctoring_event(
                        interview_id=interview_id,
                        event_type="tab_switch",
                        severity="high",
                        description="Candidate switched to another tab"
                    )
                    await websocket.send_json({
                        "type": "violation_warning",
                        "event": "tab_switch",
                        "count": violation_count
                    })

            elif msg_type == "fullscreen_exit":
                violation_count = db_service.save_proctoring_event(
                    interview_id=interview_id,
                    event_type="fullscreen_exit",
                    severity="high",
                    description="Candidate exited full-screen mode"
                )
                await websocket.send_json({
                    "type": "violation_warning",
                    "event": "fullscreen_exit",
                    "count": violation_count
                })

            elif msg_type == "start_interview":
                # Check if this is a resume
                interview = db_service.get_interview(interview_id)
                if interview and interview.get("Status") == "interrupted":
                    # Resume the interview
                    resume_data = interview_service.resume_interview(interview_id)
                    await websocket.send_json({
                        "type": "config",
                        "data": {
                            "silence_timeout": settings.silence_timeout_seconds,
                            "answer_time_limit": settings.answer_time_limit_seconds,
                            "total_questions": interview.get("TotalQuestions", settings.max_questions),
                        }
                    })
                    await websocket.send_json({
                        "type": "resumed",
                        "data": {
                            "current_question_index": interview.get("CurrentQuestionIndex", 1),
                            "total_questions": interview.get("TotalQuestions", settings.max_questions)
                        }
                    })
                    # Get next question from where we left off
                    question_data = await interview_service.get_next_question(interview_id)
                    if question_data.get("is_complete"):
                        await websocket.send_json({"type": "interview_complete"})
                    else:
                        await websocket.send_json({
                            "type": "question",
                            "data": question_data
                        })
                else:
                    interview_service.start_interview(interview_id)
                    # Send config to frontend
                    i_data = db_service.get_interview(interview_id)
                    await websocket.send_json({
                        "type": "config",
                        "data": {
                            "silence_timeout": settings.silence_timeout_seconds,
                            "answer_time_limit": settings.answer_time_limit_seconds,
                            "total_questions": i_data.get("TotalQuestions", settings.max_questions) if i_data else settings.max_questions,
                        }
                    })

                    # Generate and send welcome message before first question
                    candidate_name = i_data.get("FullName", "Candidate") if i_data else "Candidate"
                    job_role = i_data.get("JobRole", "the position") if i_data else "the position"
                    welcome_data = await interview_service.generate_welcome(candidate_name, job_role)
                    await websocket.send_json({
                        "type": "welcome",
                        "data": welcome_data
                    })

                    # Generate first question (from pre-generated list)
                    question_data = await interview_service.get_next_question(interview_id)
                    await websocket.send_json({
                        "type": "question",
                        "data": question_data
                    })

            elif msg_type == "audio":
                audio_b64 = message.get("data", "")
                question_index = message.get("question_index", 1)

                if audio_b64:
                    audio_bytes = base64.b64decode(audio_b64)

                    # Transcribe answer (no evaluation - done post-interview)
                    result = await interview_service.process_answer(
                        interview_id=interview_id,
                        question_index=question_index,
                        audio_bytes=audio_bytes
                    )

                    # Automatically generate next question (main or follow-up)
                    answer_text = result.get("answer_text", "")
                    question_data = await interview_service.get_next_question(
                        interview_id, answer_text
                    )

                    if question_data.get("is_complete"):
                        # Generate closing message with audio
                        i_data = db_service.get_interview(interview_id)
                        candidate_name = i_data.get("FullName", "Candidate") if i_data else "Candidate"
                        job_role = i_data.get("JobRole", "the position") if i_data else "the position"
                        closing_data = await interview_service.generate_closing(candidate_name, job_role)
                        await websocket.send_json({
                            "type": "closing",
                            "data": closing_data
                        })
                        # Trigger batch evaluation in background
                        asyncio.create_task(
                            interview_service.evaluate_all_answers(interview_id)
                        )
                    else:
                        await websocket.send_json({
                            "type": "question",
                            "data": question_data
                        })

            elif msg_type == "skip_question":
                # Skip functionality disabled
                pass

    except WebSocketDisconnect:
        # Save state for resume on disconnect
        try:
            interview = db_service.get_interview(interview_id)
            if interview and interview.get("Status") == "in_progress":
                interview_service.save_resume_state(interview_id, "Connection lost")
        except Exception:
            pass
        active_connections.pop(interview_id, None)
    except Exception as e:
        # Save state for resume on error
        try:
            interview = db_service.get_interview(interview_id)
            if interview and interview.get("Status") == "in_progress":
                interview_service.save_resume_state(interview_id, f"Error: {str(e)}")
        except Exception:
            pass
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except Exception:
            pass
        active_connections.pop(interview_id, None)


async def _process_proctoring_frame(interview_id: int, frame_b64: str) -> dict:
    """Process a base64 frame for proctoring in a thread."""
    frame_data = base64.b64decode(frame_b64)
    nparr = np.frombuffer(frame_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        return {"error": "Invalid frame"}

    # Run CPU-intensive work in thread
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, proctoring_service.process_frame, img)

    # Save violations (log only, no termination)
    for violation in result.get("violations", []):
        db_service.save_proctoring_event(
            interview_id=interview_id,
            event_type=violation["type"],
            severity=violation["severity"],
            description=violation["description"]
        )

    return result
