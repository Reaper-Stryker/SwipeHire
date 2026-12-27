from fastapi import APIRouter, File, UploadFile, status

from app.core.responses import error_response

router = APIRouter()


@router.post("/upload", summary="Upload PDF resume for parsing (placeholder)")
def upload_resume(file: UploadFile = File(...)):
    return error_response(
        message="Resume upload endpoint is not implemented yet (feature/ai-matching).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
