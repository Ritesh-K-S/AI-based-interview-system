import os
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()
_templates_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")
templates = Jinja2Templates(directory=_templates_dir)


# ============================================
# Admin Pages
# ============================================

@router.get("/")
async def admin_login_page(request: Request):
    return templates.TemplateResponse(name="admin_login.html", request=request)


@router.get("/dashboard")
async def admin_dashboard_page(request: Request):
    return templates.TemplateResponse(name="admin_dashboard.html", request=request)


# ============================================
# Interview Pages (candidate-facing)
# ============================================

@router.get("/interview/briefing")
async def interview_briefing_page(request: Request):
    return templates.TemplateResponse(name="interview_briefing.html", request=request)


@router.get("/interview/system-check")
async def system_check_page(request: Request):
    return templates.TemplateResponse(name="system_check.html", request=request)


@router.get("/interview/start")
async def interview_page(request: Request):
    return templates.TemplateResponse(name="interview.html", request=request)


@router.get("/interview/report/{interview_id}")
async def interview_report_page(request: Request, interview_id: int):
    return templates.TemplateResponse(
        name="report.html",
        request=request,
        context={"request": request, "interview_id": interview_id}
    )
