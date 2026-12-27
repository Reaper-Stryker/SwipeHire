from fastapi import APIRouter, Depends, status

from app.core.deps import get_current_user
from app.core.responses import error_response
from app.models.user import User

router = APIRouter()


@router.get("/recommendations", summary="Get AI-matched jobs (placeholder)")
def get_recommendations(current_user: User = Depends(get_current_user)):
    return error_response(
        message="Recommendations endpoint is not implemented yet.",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
