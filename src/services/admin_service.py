from datetime import datetime, timedelta, timezone
from typing import Optional, List
from config import get_settings
from services.db_service import DatabaseService
from services.auth_service import AuthService
from services.email_service import EmailService
from providers.factory import get_llm_provider


class AdminService:
    """
    Admin service that handles all admin operations:
    login, job management, interview creation with question pre-generation.
    """

    def __init__(self):
        self.settings = get_settings()
        self.db = DatabaseService()
        self.auth = AuthService()
        self.email = EmailService()

    # ============================================
    # Authentication
    # ============================================

    def login(self, username: str, password: str) -> Optional[dict]:
        admin = self.db.admin_login(username)
        if not admin:
            return None
        if not self.auth.verify_password(password, admin["PasswordHash"]):
            return None

        role = admin.get("RoleName", "admin")
        token = self.auth.create_admin_token(admin["AdminId"], admin["Username"], role)
        return {
            "access_token": token,
            "token_type": "bearer",
            "admin_id": admin["AdminId"],
            "username": admin["Username"],
            "full_name": admin["FullName"],
            "role": role
        }

    def verify_token(self, token: str) -> Optional[dict]:
        return self.auth.verify_admin_token(token)

    # ============================================
    # Job Position Management
    # ============================================

    def create_job(self, admin_id: int, title: str, description: str = None,
                   department: str = None, location: str = None,
                   experience_min: int = 0, experience_max: int = 99,
                   required_skills: str = None, total_openings: int = 1) -> dict:
        job_id = self.db.create_job_position(
            title=title, description=description, department=department,
            location=location, experience_min=experience_min,
            experience_max=experience_max, required_skills=required_skills,
            total_openings=total_openings, admin_id=admin_id
        )
        return {"job_id": job_id}

    def get_jobs(self, status: str = None, job_id: int = None) -> List[dict]:
        return self.db.get_job_positions(status=status, job_id=job_id)

    def update_job(self, job_id: int, **kwargs) -> bool:
        return self.db.update_job_position(job_id, **kwargs)

    # ============================================
    # Question Pre-Generation
    # ============================================

    async def generate_questions_for_job(self, job_id: int) -> List[dict]:
        """Generate questions for a job if not already generated."""
        existing = self.db.get_job_questions(job_id)
        if existing:
            return existing

        # Get job details
        jobs = self.db.get_job_positions(job_id=job_id)
        if not jobs:
            raise ValueError("Job not found")

        job = jobs[0]
        llm = get_llm_provider()

        questions = await llm.generate_job_questions(
            job_title=job["Title"],
            job_description=job.get("Description", ""),
            required_skills=job.get("RequiredSkills", ""),
            num_questions=self.settings.questions_per_job
        )

        # Save to DB (1-based indexing)
        for i, q in enumerate(questions, start=1):
            self.db.save_job_question(
                job_id=job_id,
                question_index=i,
                question_text=q["question"],
                difficulty=q.get("difficulty", "medium"),
                category=q.get("category", "technical")
            )

        return self.db.get_job_questions(job_id)

    # ============================================
    # Interview Creation (Admin Flow)
    # ============================================

    async def create_interview(self, admin_id: int, candidate_id: int,
                               job_id: int, total_questions: int = 5) -> dict:
        """Create interview, generate questions if needed, send email."""
        # Get job info
        jobs = self.db.get_job_positions(job_id=job_id)
        if not jobs:
            raise ValueError("Job not found")
        job = jobs[0]

        if job["Status"] not in ("open",):
            raise ValueError(f"Job is not open. Current status: {job['Status']}")

        # Get candidate info
        candidates = self.db.get_candidates()
        candidate = next((c for c in candidates if c["CandidateId"] == candidate_id), None)
        if not candidate:
            raise ValueError("Candidate not found")

        # Generate questions for this job if not already present
        await self.generate_questions_for_job(job_id)

        # Create interview token
        token_expires = datetime.now(timezone.utc) + timedelta(
            hours=self.settings.interview_token_expire_hours
        )

        # Create interview (this will also deffer old pending interviews for same candidate+job)
        interview_id = self.db.create_interview(
            candidate_id=candidate_id,
            job_id=job_id,
            total_questions=total_questions,
            created_by_admin_id=admin_id,
            interview_token=None,  # Will set after we have interview_id
            token_expires_at=token_expires
        )

        # Now create the JWT token with interview_id
        token = self.auth.create_interview_token(
            interview_id=interview_id,
            candidate_email=candidate["Email"],
            candidate_id=candidate_id
        )

        # Update interview with token
        self.db.update_interview_status(interview_id, "pending")
        # We need to save the token - use a direct update approach
        conn = self.db._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE Interviews SET InterviewToken=? WHERE InterviewId=?",
                token, interview_id
            )
            conn.commit()
        finally:
            conn.close()

        # Build interview link (same server, clean URL)
        interview_link = f"{self.settings.frontend_url}/interview/briefing?token={token}"

        # Send email
        email_sent = self.email.send_interview_invitation(
            to_email=candidate["Email"],
            candidate_name=candidate["FullName"],
            job_title=job["Title"],
            job_description=job.get("Description", ""),
            interview_link=interview_link,
            expires_at=token_expires.strftime("%Y-%m-%d %H:%M UTC")
        )

        if email_sent:
            self.db.mark_email_sent(interview_id)

        return {
            "interview_id": interview_id,
            "interview_token": token,
            "interview_link": interview_link,
            "email_sent": email_sent,
            "expires_at": token_expires.isoformat()
        }

    # ============================================
    # Candidate Management
    # ============================================

    def get_candidates(self, search_term: str = None) -> List[dict]:
        return self.db.get_candidates(search_term)

    def create_candidate(self, full_name: str, email: str, phone: str = None) -> int:
        return self.db.create_candidate(full_name, email, phone)

    # ============================================
    # Dashboard
    # ============================================

    def get_interviews(self, admin_id: int = None, job_id: int = None,
                       status: str = None) -> List[dict]:
        return self.db.get_admin_interviews(admin_id, job_id, status)

    # ============================================
    # Super Admin - Delete Operations
    # ============================================

    def delete_job(self, job_id: int) -> None:
        self.db.delete_job(job_id)

    def delete_candidate(self, candidate_id: int) -> None:
        self.db.delete_candidate(candidate_id)

    # ============================================
    # Super Admin - Admin User Management
    # ============================================

    def get_admins(self) -> List[dict]:
        return self.db.get_admins()

    def create_admin(self, username: str, email: str, password: str,
                     full_name: str, role_id: int = 2) -> Optional[dict]:
        password_hash = self.auth.hash_password(password)
        admin_id = self.db.create_admin(username, email, password_hash, full_name, role_id)
        if not admin_id:
            return None
        return {"admin_id": admin_id, "username": username, "role_id": role_id}

    def delete_admin(self, admin_id: int) -> None:
        self.db.delete_admin(admin_id)
