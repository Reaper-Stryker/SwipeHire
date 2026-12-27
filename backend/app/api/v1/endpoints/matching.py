from fastapi import APIRouter, status

from app.core.responses import error_response

router = APIRouter()


@router.get("/recommendations", summary="Get AI-matched jobs (placeholder)")
def get_recommendations():
    return error_response(
        message="Recommendations endpoint is not implemented yet (feature/ai-matching).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
