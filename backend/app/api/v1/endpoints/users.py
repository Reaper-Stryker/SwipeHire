from fastapi import APIRouter, status

from app.core.responses import error_response
from app.schemas.auth import UserProfileUpdateRequest

router = APIRouter()


@router.get("/me", summary="Get current user profile (placeholder)")
def get_me():
    return error_response(
        message="Get current user endpoint is not implemented yet (feature/backend).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )


@router.put("/me", summary="Update current user profile (placeholder)")
def update_me(payload: UserProfileUpdateRequest):
    return error_response(
        message="Update profile endpoint is not implemented yet (feature/backend).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
