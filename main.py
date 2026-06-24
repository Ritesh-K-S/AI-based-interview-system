import os
import sys

# Add src to Python path so internal imports work unchanged
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import get_settings
from routers import interview, system_check, proctoring, websocket_router
from routers import admin, pages

settings = get_settings()

# Resolve paths relative to src/
SRC_DIR = os.path.join(os.path.dirname(__file__), "src")

# Ensure upload directory exists
upload_dir = settings.resolved_upload_dir
os.makedirs(upload_dir, exist_ok=True)

app = FastAPI(
    title="AI Interview System",
    version="1.0.0",
    description="AI Voice-Based Interview System with Real-Time Proctoring"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routers
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(interview.router, prefix="/api/interview", tags=["Interview"])
app.include_router(system_check.router, prefix="/api/system-check", tags=["System Check"])
app.include_router(proctoring.router, prefix="/api/proctoring", tags=["Proctoring"])
app.include_router(websocket_router.router, tags=["WebSocket"])

# Static files (CSS, JS)
app.mount("/static", StaticFiles(directory=os.path.join(SRC_DIR, "static")), name="static")

# Serve uploaded files
app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")

# Page routes (must be AFTER static mounts)
app.include_router(pages.router, tags=["Pages"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_env == "development"
    )
