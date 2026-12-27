from fastapi import APIRouter

from app.config import settings
from app.core.responses import success_response

router = APIRouter()


@router.get("/health", summary="API health check")
def health_check():
    """Verify the FastAPI server is running and show DB configuration status."""
    return success_response(
        message="SwipeHire API is running",
        data={
            "status": "ok",
            "environment": settings.app_env,
            "database_configured": settings.is_database_configured,
        },
    )
