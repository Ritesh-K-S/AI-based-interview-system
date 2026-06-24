from fastapi import APIRouter, HTTPException, Request, Depends
from models.schemas import (
    AdminLogin, AdminTokenResponse, JobPositionCreate,
    JobPositionUpdate, CandidateCreate, InterviewCreate, AdminCreate
)
from services.admin_service import AdminService
from middleware.auth import get_admin_from_request

router = APIRouter()
admin_service = AdminService()


def require_super_admin(request: Request):
    """Check that the logged-in admin has super_admin role."""
    admin = get_admin_from_request(request)
    if admin.get("role") != "super_admin":
        raise HTTPException(status_code=403, detail="Super Admin access required")
    return admin


# ============================================
# Auth
# ============================================

@router.post("/login", response_model=AdminTokenResponse)
async def admin_login(data: AdminLogin):
    result = admin_service.login(data.username, data.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return result


@router.get("/me")
async def admin_me(request: Request):
    admin = get_admin_from_request(request)
    return {"admin_id": admin["sub"], "username": admin["username"]}


# ============================================
# Job Positions
# ============================================

@router.post("/jobs")
async def create_job(data: JobPositionCreate, request: Request):
    admin = get_admin_from_request(request)
    result = admin_service.create_job(
        admin_id=int(admin["sub"]),
        title=data.title,
        description=data.description,
        department=data.department,
        location=data.location,
        experience_min=data.experience_min_years,
        experience_max=data.experience_max_years,
        required_skills=data.required_skills,
        total_openings=data.total_openings
    )
    return result


@router.get("/jobs")
async def get_jobs(request: Request, status: str = None, job_id: int = None):
    get_admin_from_request(request)
    return admin_service.get_jobs(status=status, job_id=job_id)


@router.put("/jobs/{job_id}")
async def update_job(job_id: int, data: JobPositionUpdate, request: Request):
    get_admin_from_request(request)
    update_data = data.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    admin_service.update_job(job_id, **update_data)
    return {"message": "Job updated"}


@router.post("/jobs/{job_id}/generate-questions")
async def generate_questions(job_id: int, request: Request):
    get_admin_from_request(request)
    questions = await admin_service.generate_questions_for_job(job_id)
    return {"questions": questions}


@router.get("/jobs/{job_id}/questions")
async def get_job_questions(job_id: int, request: Request):
    get_admin_from_request(request)
    from services.db_service import DatabaseService
    db = DatabaseService()
    return db.get_job_questions(job_id)


# ============================================
# Candidates
# ============================================

@router.get("/candidates")
async def get_candidates(request: Request, search: str = None):
    get_admin_from_request(request)
    return admin_service.get_candidates(search)


@router.post("/candidates")
async def create_candidate(data: CandidateCreate, request: Request):
    get_admin_from_request(request)
    cid = admin_service.create_candidate(data.full_name, data.email, data.phone)
    if not cid:
        raise HTTPException(status_code=500, detail="Failed to create candidate")
    return {"candidate_id": cid}


# ============================================
# Interview Management
# ============================================

@router.post("/interviews")
async def create_interview(data: InterviewCreate, request: Request):
    admin = get_admin_from_request(request)
    try:
        result = await admin_service.create_interview(
            admin_id=int(admin["sub"]),
            candidate_id=data.candidate_id,
            job_id=data.job_id,
            total_questions=data.total_questions
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/interviews")
async def get_interviews(request: Request, job_id: int = None, status: str = None):
    admin = get_admin_from_request(request)
    return admin_service.get_interviews(
        admin_id=int(admin["sub"]), job_id=job_id, status=status
    )


# ============================================
# Super Admin Only - Delete Operations
# ============================================

@router.delete("/jobs/{job_id}")
async def delete_job(job_id: int, request: Request):
    require_super_admin(request)
    admin_service.delete_job(job_id)
    return {"message": "Job and all related data deleted"}


@router.delete("/candidates/{candidate_id}")
async def delete_candidate(candidate_id: int, request: Request):
    require_super_admin(request)
    admin_service.delete_candidate(candidate_id)
    return {"message": "Candidate and all related data deleted"}


# ============================================
# Super Admin Only - Admin User Management
# ============================================

@router.get("/admins")
async def get_admins(request: Request):
    require_super_admin(request)
    return admin_service.get_admins()


@router.post("/admins")
async def create_admin(data: AdminCreate, request: Request):
    require_super_admin(request)
    result = admin_service.create_admin(
        username=data.username, email=data.email,
        password=data.password, full_name=data.full_name,
        role_id=data.role_id
    )
    if not result:
        raise HTTPException(status_code=400, detail="Failed to create admin. Username or email may already exist.")
    return result


@router.delete("/admins/{admin_id}")
async def delete_admin(admin_id: int, request: Request):
    admin = require_super_admin(request)
    if int(admin["sub"]) == admin_id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    admin_service.delete_admin(admin_id)
    return {"message": "Admin deleted"}
