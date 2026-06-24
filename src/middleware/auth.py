from fastapi import Request, HTTPException
from services.auth_service import AuthService

auth_service = AuthService()


def get_admin_from_request(request: Request) -> dict:
    """Extract and verify admin JWT from Authorization header."""
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    token = auth_header[7:]
    payload = auth_service.verify_admin_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return payload
