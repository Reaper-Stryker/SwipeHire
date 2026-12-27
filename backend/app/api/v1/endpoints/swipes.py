from fastapi import APIRouter, status

from app.core.responses import error_response
from app.schemas.interaction import SwipeCreateRequest

router = APIRouter()


@router.post("", summary="Record a swipe action (placeholder)")
def record_swipe(payload: SwipeCreateRequest):
    return error_response(
        message="Swipe endpoint is not implemented yet (feature/tracker).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
