from fastapi import APIRouter

from app.api.v1.endpoints import (
    applications,
    auth,
    health,
    jobs,
    matching,
    resume,
    swipes,
    users,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
api_router.include_router(resume.router, prefix="/resume", tags=["Resume"])
api_router.include_router(matching.router, prefix="/matching", tags=["Matching"])
api_router.include_router(swipes.router, prefix="/swipes", tags=["Swipes"])
api_router.include_router(
    applications.router, prefix="/applications", tags=["Applications"]
)
