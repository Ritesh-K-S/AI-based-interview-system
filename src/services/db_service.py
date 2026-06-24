import pyodbc
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Any
from config import get_settings

# IST offset: UTC+5:30
IST = timezone(timedelta(hours=5, minutes=30))


def _format_datetime_ist(value) -> str:
    """Convert a datetime to IST and format as '01 Jan 2026, 02:30 PM'."""
    if not isinstance(value, datetime):
        return value
    if value.tzinfo is None:
        # Assume UTC if naive
        value = value.replace(tzinfo=timezone.utc)
    ist_dt = value.astimezone(IST)
    return ist_dt.strftime("%d %b %Y, %I:%M %p")


class DatabaseService:
    """Service for all database operations via stored procedures."""

    def __init__(self):
        self.settings = get_settings()

    def _get_connection(self) -> pyodbc.Connection:
        return pyodbc.connect(self.settings.db_connection_string)

    def _execute_sp(self, sp_name: str, params: dict = None) -> List[dict]:
        """Execute a stored procedure and return results as list of dicts."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            if params:
                param_placeholders = ", ".join([f"@{k}=?" for k in params.keys()])
                sql = f"EXEC {sp_name} {param_placeholders}"
                cursor.execute(sql, list(params.values()))
            else:
                cursor.execute(f"EXEC {sp_name}")

            results = []
            if cursor.description:
                columns = [col[0] for col in cursor.description]
                for row in cursor.fetchall():
                    row_dict = dict(zip(columns, row))
                    # Format all datetime columns to IST
                    for key, val in row_dict.items():
                        if isinstance(val, datetime):
                            row_dict[key] = _format_datetime_ist(val)
                    results.append(row_dict)

            conn.commit()
            return results
        finally:
            conn.close()

    # ============================================
    # Candidate Operations
    # ============================================

    def create_candidate(self, full_name: str, email: str, phone: Optional[str] = None) -> int:
        results = self._execute_sp("sp_CreateCandidate", {
            "FullName": full_name,
            "Email": email,
            "Phone": phone
        })
        if results:
            return results[0].get("CandidateId")
        return None

    # ============================================
    # Interview Operations
    # ============================================

    def create_interview(self, candidate_id: int, job_id: int, total_questions: int = 5,
                         created_by_admin_id: int = None,
                         interview_token: str = None, token_expires_at=None) -> int:
        params = {
            "CandidateId": candidate_id,
            "JobId": job_id,
            "TotalQuestions": total_questions
        }
        if created_by_admin_id is not None:
            params["CreatedByAdminId"] = created_by_admin_id
        if interview_token is not None:
            params["InterviewToken"] = interview_token
        if token_expires_at is not None:
            params["TokenExpiresAt"] = token_expires_at

        results = self._execute_sp("sp_CreateInterview", params)
        if results:
            return results[0].get("InterviewId")
        return None

    def get_interview(self, interview_id: int) -> Optional[dict]:
        results = self._execute_sp("sp_GetInterview", {
            "InterviewId": interview_id
        })
        return results[0] if results else None

    def update_interview_status(
        self, interview_id: int, status: str,
        current_question_index: Optional[int] = None,
        is_terminated: Optional[bool] = None,
        termination_reason: Optional[str] = None
    ) -> bool:
        params = {"InterviewId": interview_id, "Status": status}
        if current_question_index is not None:
            params["CurrentQuestionIndex"] = current_question_index
        if is_terminated is not None:
            params["IsTerminated"] = is_terminated
        if termination_reason is not None:
            params["TerminationReason"] = termination_reason

        self._execute_sp("sp_UpdateInterviewStatus", params)
        return True

    # ============================================
    # Question Operations
    # ============================================

    def save_interview_question(
        self, interview_id: int, question_index: int, question_text: str,
        question_audio_url: Optional[str] = None,
        answer_text: Optional[str] = None,
        answer_audio_url: Optional[str] = None,
        answer_duration: Optional[int] = None,
        score: Optional[float] = None,
        feedback: Optional[str] = None,
        is_follow_up: bool = False,
        follow_up_asked: bool = False,
        job_question_id: Optional[int] = None
    ) -> int:
        params = {
            "InterviewId": interview_id,
            "QuestionIndex": question_index,
            "QuestionText": question_text,
            "IsFollowUp": is_follow_up,
            "FollowUpAsked": follow_up_asked
        }
        if question_audio_url:
            params["QuestionAudioUrl"] = question_audio_url
        if answer_text:
            params["AnswerText"] = answer_text
        if answer_audio_url:
            params["AnswerAudioUrl"] = answer_audio_url
        if answer_duration is not None:
            params["AnswerDuration"] = answer_duration
        if score is not None:
            params["Score"] = score
        if feedback:
            params["Feedback"] = feedback
        if job_question_id is not None:
            params["JobQuestionId"] = job_question_id

        results = self._execute_sp("sp_SaveInterviewQuestion", params)
        return results[0].get("QuestionId") if results else None

    def get_interview_questions(self, interview_id: int) -> List[dict]:
        """Get all questions for an interview, ordered by QuestionIndex."""
        return self._execute_sp("sp_GetInterviewQuestions", {"InterviewId": interview_id})

    def save_answer_to_last_question(self, interview_id: int, answer_text: str) -> Optional[dict]:
        """Save answer to the last unanswered question. Returns info about which question was answered."""
        results = self._execute_sp("sp_SaveAnswerToLastQuestion", {
            "InterviewId": interview_id,
            "AnswerText": answer_text
        })
        return results[0] if results else None

    def get_interview_state(self, interview_id: int) -> dict:
        """Get interview state + question history for next question decision. Returns multi-result."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("EXEC sp_GetInterviewState @InterviewId=?", interview_id)

            # Result set 1: Interview info
            interview_info = None
            if cursor.description:
                columns = [col[0] for col in cursor.description]
                row = cursor.fetchone()
                if row:
                    interview_info = dict(zip(columns, row))

            # Result set 2: Question history
            questions = []
            if cursor.nextset() and cursor.description:
                columns = [col[0] for col in cursor.description]
                for row in cursor.fetchall():
                    questions.append(dict(zip(columns, row)))

            conn.commit()
            return {"interview": interview_info, "questions": questions}
        finally:
            conn.close()

    def get_unevaluated_answers(self, interview_id: int) -> List[dict]:
        """Get answers that haven't been evaluated yet."""
        return self._execute_sp("sp_GetUnevaluatedAnswers", {"InterviewId": interview_id})

    # ============================================
    # Proctoring Operations
    # ============================================

    def save_proctoring_event(
        self, interview_id: int, event_type: str,
        severity: str, description: Optional[str] = None,
        frame_url: Optional[str] = None
    ) -> int:
        params = {
            "InterviewId": interview_id,
            "EventType": event_type,
            "Severity": severity
        }
        if description:
            params["Description"] = description
        if frame_url:
            params["FrameUrl"] = frame_url

        results = self._execute_sp("sp_SaveProctoringEvent", params)
        return results[0].get("ViolationCount", 0) if results else 0

    # ============================================
    # System Check Operations
    # ============================================

    def save_system_check_result(
        self, interview_id: int, camera_working: bool,
        microphone_working: bool, speaker_working: bool,
        face_detected: bool, brightness_ok: bool,
        practice_recording_done: bool
    ) -> bool:
        results = self._execute_sp("sp_SaveSystemCheckResult", {
            "InterviewId": interview_id,
            "CameraWorking": camera_working,
            "MicrophoneWorking": microphone_working,
            "SpeakerWorking": speaker_working,
            "FaceDetected": face_detected,
            "BrightnessOk": brightness_ok,
            "PracticeRecordingDone": practice_recording_done
        })
        return results[0].get("AllChecksPassed", False) if results else False

    # ============================================
    # Report Operations
    # ============================================

    def get_interview_report(self, interview_id: int) -> dict:
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("EXEC sp_GetInterviewReport @InterviewId=?", interview_id)

            # First result set - interview summary
            summary = None
            if cursor.description:
                columns = [col[0] for col in cursor.description]
                row = cursor.fetchone()
                if row:
                    summary = dict(zip(columns, row))

            # Second result set - questions
            questions = []
            if cursor.nextset() and cursor.description:
                columns = [col[0] for col in cursor.description]
                for row in cursor.fetchall():
                    questions.append(dict(zip(columns, row)))

            # Third result set - proctoring events
            events = []
            if cursor.nextset() and cursor.description:
                columns = [col[0] for col in cursor.description]
                for row in cursor.fetchall():
                    events.append(dict(zip(columns, row)))

            return {
                "summary": summary,
                "questions": questions,
                "proctoring_events": events
            }
        finally:
            conn.close()

    # ============================================
    # Admin Operations
    # ============================================

    def admin_login(self, username: str) -> Optional[dict]:
        results = self._execute_sp("sp_AdminLogin", {"Username": username})
        return results[0] if results else None

    # ============================================
    # Job Position Operations
    # ============================================

    def create_job_position(self, title: str, description: str = None,
                            department: str = None, location: str = None,
                            experience_min: int = 0, experience_max: int = 99,
                            required_skills: str = None, total_openings: int = 1,
                            admin_id: int = None) -> int:
        results = self._execute_sp("sp_CreateJobPosition", {
            "Title": title,
            "Description": description,
            "Department": department,
            "Location": location,
            "ExperienceMinYears": experience_min,
            "ExperienceMaxYears": experience_max,
            "RequiredSkills": required_skills,
            "TotalOpenings": total_openings,
            "CreatedByAdminId": admin_id
        })
        return results[0].get("JobId") if results else None

    def get_job_positions(self, status: str = None, job_id: int = None) -> List[dict]:
        params = {}
        if status:
            params["Status"] = status
        if job_id:
            params["JobId"] = job_id
        return self._execute_sp("sp_GetJobPositions", params if params else None)

    def update_job_position(self, job_id: int, **kwargs) -> bool:
        param_map = {
            "title": "Title", "description": "Description",
            "department": "Department", "location": "Location",
            "experience_min_years": "ExperienceMinYears",
            "experience_max_years": "ExperienceMaxYears",
            "required_skills": "RequiredSkills",
            "status": "Status", "total_openings": "TotalOpenings"
        }
        params = {"JobId": job_id}
        for py_key, sql_key in param_map.items():
            if py_key in kwargs and kwargs[py_key] is not None:
                params[sql_key] = kwargs[py_key]
        self._execute_sp("sp_UpdateJobPosition", params)
        return True

    # ============================================
    # Job Question Operations
    # ============================================

    def save_job_question(self, job_id: int, question_index: int,
                          question_text: str, difficulty: str = "medium",
                          category: str = None) -> int:
        results = self._execute_sp("sp_SaveJobQuestion", {
            "JobId": job_id,
            "QuestionIndex": question_index,
            "QuestionText": question_text,
            "Difficulty": difficulty,
            "Category": category
        })
        return results[0].get("JobQuestionId") if results else None

    def get_job_questions(self, job_id: int) -> List[dict]:
        return self._execute_sp("sp_GetJobQuestions", {"JobId": job_id})

    # ============================================
    # Interview Token Operations
    # ============================================

    def get_interview_by_token(self, token: str) -> Optional[dict]:
        results = self._execute_sp("sp_GetInterviewByToken", {"InterviewToken": token})
        return results[0] if results else None

    # ============================================
    # Interview Resume Operations
    # ============================================

    def save_interview_resume_data(self, interview_id: int, resume_data: str,
                                   interruption_reason: str = None) -> bool:
        self._execute_sp("sp_SaveInterviewResumeData", {
            "InterviewId": interview_id,
            "ResumeData": resume_data,
            "InterruptionReason": interruption_reason
        })
        return True

    def resume_interview(self, interview_id: int) -> Optional[dict]:
        results = self._execute_sp("sp_ResumeInterview", {"InterviewId": interview_id})
        return results[0] if results else None

    # ============================================
    # Candidate List Operations
    # ============================================

    def get_candidates(self, search_term: str = None) -> List[dict]:
        params = {}
        if search_term:
            params["SearchTerm"] = search_term
        return self._execute_sp("sp_GetCandidates", params if params else None)

    # ============================================
    # Admin Interview Dashboard
    # ============================================

    def get_admin_interviews(self, admin_id: int = None, job_id: int = None,
                             status: str = None) -> List[dict]:
        params = {}
        if admin_id:
            params["AdminId"] = admin_id
        if job_id:
            params["JobId"] = job_id
        if status:
            params["Status"] = status
        return self._execute_sp("sp_GetAdminInterviews", params if params else None)

    def mark_email_sent(self, interview_id: int) -> None:
        self._execute_sp("sp_MarkEmailSent", {"InterviewId": interview_id})

    # ============================================
    # Delete Operations (Super Admin)
    # ============================================

    def delete_job(self, job_id: int) -> None:
        self._execute_sp("sp_DeleteJob", {"JobId": job_id})

    def delete_candidate(self, candidate_id: int) -> None:
        self._execute_sp("sp_DeleteCandidate", {"CandidateId": candidate_id})

    # ============================================
    # Admin User Management (Super Admin)
    # ============================================

    def get_admins(self) -> List[dict]:
        return self._execute_sp("sp_GetAdmins")

    def create_admin(self, username: str, email: str, password_hash: str,
                     full_name: str, role_id: int = 2) -> Optional[int]:
        results = self._execute_sp("sp_CreateAdmin", {
            "Username": username,
            "Email": email,
            "PasswordHash": password_hash,
            "FullName": full_name,
            "RoleId": role_id
        })
        return results[0].get("AdminId") if results else None

    def delete_admin(self, admin_id: int) -> None:
        self._execute_sp("sp_DeleteAdmin", {"AdminId": admin_id})

    # ============================================
    # OTP Operations
    # ============================================

    def create_otp(self, email: str, otp_code: str, interview_id: int,
                   max_attempts: int, expires_at) -> int:
        results = self._execute_sp("sp_CreateOTP", {
            "Email": email,
            "OtpCode": otp_code,
            "InterviewId": interview_id,
            "MaxAttempts": max_attempts,
            "ExpiresAt": expires_at
        })
        return results[0].get("OtpId") if results else None

    def verify_otp(self, email: str, otp_code: str) -> dict:
        results = self._execute_sp("sp_VerifyOTP", {
            "Email": email,
            "OtpCode": otp_code
        })
        return results[0] if results else None

    def invalidate_otp(self, email: str) -> None:
        self._execute_sp("sp_InvalidateOTP", {"Email": email})
