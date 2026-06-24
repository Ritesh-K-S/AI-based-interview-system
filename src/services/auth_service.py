import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from config import get_settings


class AuthService:
    """Handles JWT token creation/validation and password hashing."""

    def __init__(self):
        self.settings = get_settings()

    # ============================================
    # Password Hashing
    # ============================================

    def hash_password(self, password: str) -> str:
        salt = secrets.token_hex(16)
        hashed = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), 100000
        )
        return f"{salt}:{hashed.hex()}"

    def verify_password(self, password: str, password_hash: str) -> bool:
        try:
            salt, stored_hash = password_hash.split(":")
            computed = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), salt.encode(), 100000
            )
            return computed.hex() == stored_hash
        except (ValueError, AttributeError):
            return False

    # ============================================
    # Admin JWT Tokens
    # ============================================

    def create_admin_token(self, admin_id: int, username: str, role: str = "admin") -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            hours=self.settings.jwt_admin_token_expire_hours
        )
        payload = {
            "sub": str(admin_id),
            "username": username,
            "role": role,
            "type": "admin",
            "exp": expire,
            "iat": datetime.now(timezone.utc)
        }
        return jwt.encode(
            payload, self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm
        )

    def verify_admin_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(
                token, self.settings.jwt_secret_key,
                algorithms=[self.settings.jwt_algorithm]
            )
            if payload.get("type") != "admin":
                return None
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    # ============================================
    # Interview Link Tokens
    # ============================================

    def create_interview_token(
        self, interview_id: int, candidate_email: str, candidate_id: int
    ) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            hours=self.settings.interview_token_expire_hours
        )
        payload = {
            "sub": str(interview_id),
            "email": candidate_email,
            "candidate_id": candidate_id,
            "type": "interview",
            "exp": expire,
            "iat": datetime.now(timezone.utc)
        }
        return jwt.encode(
            payload, self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm
        )

    def verify_interview_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(
                token, self.settings.jwt_secret_key,
                algorithms=[self.settings.jwt_algorithm]
            )
            if payload.get("type") != "interview":
                return None
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
