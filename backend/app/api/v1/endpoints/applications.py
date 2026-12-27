from fastapi import APIRouter, status

from app.core.responses import error_response

router = APIRouter()


@router.get("", summary="List tracked job applications (placeholder)")
def list_applications():
    return error_response(
        message="Applications endpoint is not implemented yet (feature/tracker).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
