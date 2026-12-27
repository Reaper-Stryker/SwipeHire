from typing import Literal, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.core.responses import success_response
from app.database.session import get_db
from app.models.user import User
from app.repositories import job_repository
from app.schemas.job import JobImportRequest
from app.services.job_ingestion import ManualJobAdapter, SourceConfig, ingest_from_adapter

router = APIRouter()


@router.get("", summary="List active jobs and internships with search, filters, and pagination")
def list_jobs(
    search: Optional[str] = Query(default=None, max_length=200),
    location: Optional[str] = Query(default=None, max_length=200),
    skill: Optional[str] = Query(default=None, max_length=120),
    job_type: Optional[str] = Query(default=None, max_length=64),
    work_mode: Optional[str] = Query(default=None, max_length=32),
    experience_level: Optional[str] = Query(default=None, max_length=64),
    sort: Literal["newest", "oldest", "title", "company"] = Query(default="newest"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    items, total, total_pages = job_repository.list_jobs(
        db,
        search=search,
        location=location,
        skill=skill,
        job_type=job_type,
        work_mode=work_mode,
        experience_level=experience_level,
        active_only=True,
        sort=sort,
        page=page,
        limit=limit,
    )
    return success_response(
        message="Jobs retrieved successfully",
        data={
            "items": [job_repository.serialize_job(job) for job in items],
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
        },
    )


@router.get("/filters", summary="Get available filter values from active jobs")
def get_job_filters(db: Session = Depends(get_db)):
    return success_response(
        message="Job filters retrieved successfully",
        data=job_repository.get_filter_options(db),
    )


@router.get("/sources", summary="List configured job sources and public sync status")
def get_job_sources(db: Session = Depends(get_db)):
    sources = job_repository.list_sources(db)
    return success_response(
        message="Job sources retrieved successfully",
        data=[job_repository.serialize_job_source_public(source) for source in sources],
    )


@router.get(
    "/sources/diagnostics",
    summary="List job sources including internal sync errors (admin only)",
)
def get_job_source_diagnostics(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    sources = job_repository.list_sources(db)
    return success_response(
        message="Job source diagnostics retrieved successfully",
        data=[job_repository.serialize_job_source_admin(source) for source in sources],
    )


@router.post(
    "/import",
    status_code=status.HTTP_200_OK,
    summary="Import jobs from a permitted source payload (admin only)",
)
def import_jobs(
    payload: JobImportRequest,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    source_config = SourceConfig(
        name=payload.source_name,
        source_type=payload.source_type,
        base_url=payload.base_url,
        attribution_text=payload.attribution_text,
    )
    adapter = ManualJobAdapter(source=source_config, jobs=payload.jobs)
    result = ingest_from_adapter(
        db,
        adapter,
        deactivate_missing=payload.deactivate_missing,
    )
    return success_response(
        message=f"Job import completed with status '{result.status}'",
        data=result.to_dict(),
    )


@router.get("/{job_id}", summary="Get details for an active job listing")
def get_job(job_id: UUID, db: Session = Depends(get_db)):
    job = job_repository.get_job_by_id(db, job_id, active_only=True)
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job listing not found or no longer active.",
        )
    return success_response(
        message="Job details retrieved successfully",
        data=job_repository.serialize_job(job),
    )
