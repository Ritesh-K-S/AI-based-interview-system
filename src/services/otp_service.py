import secrets
import string
from datetime import datetime, timedelta, timezone
from typing import Optional
from config import get_settings
from services.db_service import DatabaseService
from services.email_service import EmailService


class OTPService:
    """
    OTP generation, DB-backed storage, verification, and email delivery.
    OTP expires after configurable minutes and allows max N attempts.
    All state is persisted in OTPVerifications table.
    """

    def __init__(self):
        self.settings = get_settings()
        self.db = DatabaseService()
        self.email_service = EmailService()

    def generate_otp(self, email: str, interview_id: int) -> str:
        """Generate a numeric OTP and store it in DB."""
        length = self.settings.otp_length
        otp = "".join(secrets.choice(string.digits) for _ in range(length))

        expires_at = datetime.now(timezone.utc) + timedelta(minutes=self.settings.otp_expire_minutes)

        self.db.create_otp(
            email=email,
            otp_code=otp,
            interview_id=interview_id,
            max_attempts=self.settings.otp_max_attempts,
            expires_at=expires_at
        )

        return otp

    def send_otp(self, email: str, candidate_name: str, interview_id: int) -> bool:
        """Generate OTP and send it via email."""
        otp = self.generate_otp(email, interview_id)

        subject = "Your Interview Verification Code"
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px;">
            <div style="max-width: 500px; margin: 0 auto; background: white; border-radius: 8px; padding: 30px; text-align: center;">
                <h1 style="color: #1d9bf0;">AI Interview System</h1>
                <h2>Verification Code</h2>
                
                <p>Dear <strong>{candidate_name}</strong>,</p>
                <p>Your one-time verification code is:</p>
                
                <div style="background: #f0f7ff; border: 2px solid #1d9bf0; border-radius: 12px; padding: 20px; margin: 20px 0;">
                    <span style="font-size: 36px; font-weight: bold; letter-spacing: 8px; color: #1d9bf0;">{otp}</span>
                </div>
                
                <p style="color: #666;">This code expires in <strong>{self.settings.otp_expire_minutes} minutes</strong>.</p>
                <p style="color: #666;">Maximum <strong>{self.settings.otp_max_attempts} attempts</strong> allowed.</p>
                
                <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="color: #999; font-size: 11px;">
                    If you did not request this code, please ignore this email.<br>
                    Do not share this code with anyone.
                </p>
            </div>
        </body>
        </html>
        """

        return self.email_service._send_email(email, subject, html_body)

    def verify_otp(self, email: str, otp: str) -> dict:
        """
        Verify OTP for given email via DB.
        Returns: {"verified": bool, "error": str|None, "interview_id": int|None, ...}
        """
        result = self.db.verify_otp(email, otp)

        if not result:
            return {"verified": False, "error": "OTP verification failed. Please try again."}

        return {
            "verified": bool(result.get("Verified", False)),
            "error": result.get("ErrorMessage"),
            "max_attempts_exceeded": bool(result.get("MaxAttemptsExceeded", False)),
            "expired": bool(result.get("Expired", False)),
            "attempts_remaining": result.get("AttemptsRemaining", 0),
            "interview_id": result.get("InterviewId")
        }

    def invalidate(self, email: str) -> None:
        """Invalidate all active OTPs for this email."""
        self.db.invalidate_otp(email)
