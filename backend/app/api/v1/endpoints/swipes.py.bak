from fastapi import APIRouter, Depends, status

from app.core.deps import get_current_user
from app.core.responses import error_response
from app.models.user import User
from app.schemas.interaction import SwipeCreateRequest

router = APIRouter()


@router.post("", summary="Record a swipe action (placeholder)")
def record_swipe(
    payload: SwipeCreateRequest,
    current_user: User = Depends(get_current_user),
):
    return error_response(
        message="Swipe endpoint is not implemented yet.",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
