from fastapi import APIRouter, Depends, File, UploadFile, status

from app.core.deps import get_current_user
from app.core.responses import error_response
from app.models.user import User

router = APIRouter()


@router.post("/upload", summary="Upload PDF resume for parsing (placeholder)")
def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    return error_response(
        message="Resume upload endpoint is not implemented yet.",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
