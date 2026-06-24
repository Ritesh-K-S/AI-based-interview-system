import os
import json
import uuid
import base64
import aiofiles
from typing import Optional, List
from config import get_settings
from providers.factory import get_voice_provider, get_llm_provider, get_stt_provider
from services.db_service import DatabaseService
from services.auth_service import AuthService


class InterviewService:
    """
    Main interview service that orchestrates the interview flow.
    Questions are pre-generated per job. During interview, main questions are
    asked from the list, with dynamic follow-up questions after each answer.
    """

    def __init__(self):
        self.settings = get_settings()
        self.db = DatabaseService()
        self.auth = AuthService()
        self.voice_provider = get_voice_provider()
        self.llm_provider = get_llm_provider()
        self.stt_provider = get_stt_provider()

    # ============================================
    # Token Validation (for candidate link)
    # ============================================

    def validate_interview_token(self, token: str) -> Optional[dict]:
        """Validate JWT token and return interview data."""
        payload = self.auth.verify_interview_token(token)
        if not payload:
            return None

        interview = self.db.get_interview_by_token(token)
        if not interview:
            return None

        # Check if interview is in a valid state to proceed
        status = interview.get("Status", "")
        if status in ("completed", "terminated", "deferred"):
            return {"error": f"Interview is {status}", "interview": interview}

        return {"interview": interview}

    # ============================================
    # Interview Lifecycle
    # ============================================

    def get_interview(self, interview_id: int) -> Optional[dict]:
        return self.db.get_interview(interview_id)

    def start_interview(self, interview_id: int) -> bool:
        return self.db.update_interview_status(interview_id, "in_progress")

    def complete_interview(self, interview_id: int) -> bool:
        return self.db.update_interview_status(interview_id, "completed")

    def terminate_interview(self, interview_id: int, reason: str) -> bool:
        return self.db.update_interview_status(
            interview_id, "terminated",
            is_terminated=True,
            termination_reason=reason
        )

    # ============================================
    # Resume Support
    # ============================================

    def save_resume_state(self, interview_id: int, reason: str = "Connection lost") -> bool:
        """Save interview state so candidate can resume later.
        Questions are already in the DB, just mark as interrupted."""
        interview = self.db.get_interview(interview_id)

        resume_data = json.dumps({
            "current_question_index": interview.get("CurrentQuestionIndex", 1) if interview else 1,
            "pending_follow_up": False
        })

        return self.db.save_interview_resume_data(
            interview_id, resume_data, reason
        )

    def resume_interview(self, interview_id: int) -> Optional[dict]:
        """Resume an interrupted interview. History is already in DB."""
        return self.db.resume_interview(interview_id)

    # ============================================
    # Question Flow (Pre-generated + Follow-ups)
    # ============================================

    async def get_next_question(self, interview_id: int, previous_answer: str = None) -> dict:
        """
        Get the next question. Flow:
        1. Save previous answer (SP handles finding correct question)
        2. If main question was answered → generate follow-up
        3. If follow-up was answered → move to next main question
        Uses SP-level logic for answer placement (1-based indexing).
        """
        # Step 1: Save the previous answer if provided
        answered_info = None
        if previous_answer:
            answered_info = self.db.save_answer_to_last_question(interview_id, previous_answer)

        # Step 2: Get interview state
        state = self.db.get_interview_state(interview_id)
        interview_info = state["interview"]
        history_rows = state["questions"]

        if not interview_info:
            raise ValueError("Interview not found")

        job_id = interview_info.get("JobId")
        job_role = interview_info.get("JobRole", "")
        current_index = interview_info.get("CurrentQuestionIndex", 1)
        total_questions = interview_info.get("TotalQuestions", 5)

        # Step 3: Decide what to do based on what was just answered
        if answered_info and answered_info.get("Saved"):
            if not answered_info.get("IsFollowUp"):
                # Main question was answered → generate follow-up
                history_for_llm = [
                    {"question": h["QuestionText"], "answer": h.get("AnswerText", "")}
                    for h in history_rows if h.get("AnswerText")
                ]

                follow_up_text = await self.llm_provider.generate_follow_up_question(
                    job_role=job_role,
                    main_question=answered_info["QuestionText"],
                    candidate_answer=previous_answer,
                    conversation_history=history_for_llm
                )

                # Follow-up index: negative of main question index (e.g. Q1→-1, Q2→-2)
                main_qi = answered_info["QuestionIndex"]
                follow_up_index = -main_qi

                audio_url = await self._generate_question_audio(
                    interview_id, f"followup_{main_qi}", follow_up_text
                )

                self.db.save_interview_question(
                    interview_id=interview_id,
                    question_index=follow_up_index,
                    question_text=follow_up_text,
                    question_audio_url=audio_url,
                    is_follow_up=True,
                    job_question_id=answered_info.get("JobQuestionId")
                )

                return {
                    "question_index": main_qi,
                    "question_text": follow_up_text,
                    "audio_url": audio_url,
                    "total_questions": total_questions,
                    "is_follow_up": True,
                    "is_complete": False
                }
            # else: follow-up was answered, fall through to next main question

        # Step 4: Check if all main questions done
        if current_index > total_questions:
            self.complete_interview(interview_id)
            return {"is_complete": True, "message": "Interview completed"}

        # Step 5: Get next main question
        question_text = None
        job_question_id = None
        if job_id:
            job_questions = self.db.get_job_questions(job_id)
            # job_questions are 1-based indexed, current_index is 1-based
            for jq in job_questions:
                if jq["QuestionIndex"] == current_index:
                    question_text = jq["QuestionText"]
                    job_question_id = jq["JobQuestionId"]
                    break

        if not question_text:
            prev_questions = [h["QuestionText"] for h in history_rows if not h.get("IsFollowUp")]
            question_text = await self.llm_provider.generate_interview_question(
                job_role=job_role,
                question_index=current_index,
                previous_questions=prev_questions,
                previous_answer=previous_answer
            )

        # Generate audio
        audio_url = await self._generate_question_audio(
            interview_id, str(current_index), question_text
        )

        # Save to InterviewQuestions
        self.db.save_interview_question(
            interview_id=interview_id,
            question_index=current_index,
            question_text=question_text,
            question_audio_url=audio_url,
            is_follow_up=False,
            job_question_id=job_question_id
        )

        # Update current index to next (1-based: after asking Q1, next is Q2)
        self.db.update_interview_status(
            interview_id, "in_progress",
            current_question_index=current_index + 1
        )

        return {
            "question_index": current_index,
            "question_text": question_text,
            "audio_url": audio_url,
            "total_questions": total_questions,
            "is_follow_up": False,
            "is_complete": False
        }

    # ============================================
    # Answer Processing
    # ============================================

    async def process_answer(
        self, interview_id: int, question_index: int,
        answer_text: Optional[str] = None,
        audio_bytes: Optional[bytes] = None,
        answer_duration: Optional[int] = None
    ) -> dict:
        """Transcribe audio and save answer. Evaluation is done post-interview."""
        if not answer_text and audio_bytes:
            answer_text = await self.stt_provider.transcribe(audio_bytes)

        if not answer_text:
            return {"error": "No answer received", "answer_text": ""}

        # Get the last question from history to update it
        history_rows = self.db.get_interview_questions(interview_id)
        question_text = ""
        if history_rows:
            question_text = history_rows[-1].get("QuestionText", "")

        return {
            "answer_text": answer_text
        }

    async def evaluate_all_answers(self, interview_id: int) -> dict:
        """Batch evaluate all unevaluated answers after interview completion."""
        interview = self.db.get_interview(interview_id)
        if not interview:
            return {"error": "Interview not found"}

        job_role = interview.get("JobRole", "")
        unevaluated = self.db.get_unevaluated_answers(interview_id)

        total_score = 0.0
        evaluated_count = 0

        for item in unevaluated:
            evaluation = await self.llm_provider.evaluate_answer(
                job_role=job_role,
                question=item["QuestionText"],
                answer=item["AnswerText"]
            )

            # Update the question record with score and feedback
            self.db.save_interview_question(
                interview_id=interview_id,
                question_index=item["QuestionIndex"],
                question_text=item["QuestionText"],
                score=evaluation["score"],
                feedback=evaluation["feedback"]
            )

            total_score += evaluation["score"]
            evaluated_count += 1

        # Update overall score on interview
        if evaluated_count > 0:
            avg_score = total_score / evaluated_count
            self.db.update_interview_status(
                interview_id, "completed"
            )

        return {
            "evaluated_count": evaluated_count,
            "average_score": round(total_score / evaluated_count, 2) if evaluated_count else 0
        }

    # ============================================
    # Welcome Message
    # ============================================

    async def generate_welcome(self, candidate_name: str, job_role: str) -> dict:
        """Generate a welcome message with audio for the candidate."""
        welcome_text = await self.llm_provider.generate_welcome_message(candidate_name, job_role)
        audio_url = await self._generate_question_audio(0, "welcome", welcome_text)
        return {
            "welcome_text": welcome_text,
            "audio_url": audio_url
        }

    async def generate_closing(self, candidate_name: str, job_role: str) -> dict:
        """Generate a closing message with audio after interview completion."""
        closing_text = await self.llm_provider.generate_closing_message(candidate_name, job_role)
        audio_url = await self._generate_question_audio(0, "closing", closing_text)
        return {
            "closing_text": closing_text,
            "audio_url": audio_url
        }

    # ============================================
    # Audio Helpers
    # ============================================

    async def _generate_question_audio(self, interview_id: int, suffix: str, text: str) -> str:
        audio_bytes = await self.voice_provider.text_to_speech(text)
        audio_format = await self.voice_provider.get_audio_format()
        # Return as base64 data URL instead of saving to file
        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
        return f"data:audio/{audio_format};base64,{audio_b64}"

    async def save_answer_audio(
        self, interview_id: int, question_index: int, audio_data: bytes
    ) -> str:
        filename = f"answer_{interview_id}_{question_index}_{uuid.uuid4().hex[:8]}.webm"
        filepath = os.path.join(self.settings.resolved_upload_dir, "answers", filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        async with aiofiles.open(filepath, "wb") as f:
            await f.write(audio_data)

        return f"/uploads/answers/{filename}"

    # ============================================
    # Report
    # ============================================

    def get_report(self, interview_id: int) -> dict:
        return self.db.get_interview_report(interview_id)

    # ============================================
    # Candidate
    # ============================================

    def create_candidate(self, full_name: str, email: str, phone: str = None) -> int:
        return self.db.create_candidate(full_name, email, phone)
