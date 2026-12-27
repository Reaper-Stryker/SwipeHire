from uuid import UUID

from fastapi import APIRouter, status

from app.core.responses import error_response

router = APIRouter()


@router.get("", summary="List jobs and internships (placeholder)")
def list_jobs():
    return error_response(
        message="List jobs endpoint is not implemented yet (feature/job-aggregation).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )


@router.get("/{job_id}", summary="Get job details by ID (placeholder)")
def get_job(job_id: UUID):
    return error_response(
        message=f"Job detail endpoint for {job_id} is not implemented yet (feature/job-aggregation).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
