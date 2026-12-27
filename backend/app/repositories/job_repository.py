from datetime import datetime, timezone
import math
from typing import Any, Dict, List, Optional, Tuple
import uuid

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.job import Job, JobSource


def _active_clause():
    now = datetime.now(timezone.utc)
    return (
        Job.is_active.is_(True),
        or_(Job.expires_at.is_(None), Job.expires_at > now),
    )


def serialize_job_source(source: JobSource) -> Dict[str, Any]:
    return {
        "id": str(source.id),
        "name": source.name,
        "base_url": source.base_url,
        "source_type": source.source_type,
        "attribution_text": source.attribution_text,
        "is_active": source.is_active,
        "last_synced_at": source.last_synced_at.isoformat() if source.last_synced_at else None,
        "last_sync_status": source.last_sync_status,
        "last_sync_error": source.last_sync_error,
    }


def serialize_job(job: Job, *, include_description: bool = True) -> Dict[str, Any]:
    source = job.source
    return {
        "id": str(job.id),
        "source_id": str(job.source_id) if job.source_id else None,
        "source_name": job.source_name or (source.name if source else None),
        "source_type": source.source_type if source else None,
        "attribution_text": source.attribution_text if source else None,
        "external_id": job.external_id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "job_type": job.job_type,
        "experience_level": job.experience_level,
        "work_mode": job.work_mode,
        "is_remote": job.is_remote,
        "salary_range": job.salary_range,
        "description": job.description if include_description else None,
        "required_skills": job.required_skills or [],
        "apply_url": job.apply_url,
        "source_url": job.source_url,
        "is_active": job.is_active,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
        "expires_at": job.expires_at.isoformat() if job.expires_at else None,
        "created_at": job.created_at.isoformat() if job.created_at else None,
    }


def list_jobs(
    db: Session,
    *,
    search: Optional[str] = None,
    location: Optional[str] = None,
    skill: Optional[str] = None,
    job_type: Optional[str] = None,
    work_mode: Optional[str] = None,
    experience_level: Optional[str] = None,
    active_only: bool = True,
    sort: str = "newest",
    page: int = 1,
    limit: int = 12,
) -> Tuple[List[Job], int, int]:
    stmt = select(Job).options(selectinload(Job.source))

    if active_only:
        for clause in _active_clause():
            stmt = stmt.where(clause)

    if search:
        pattern = f"%{search.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(Job.title).like(pattern),
                func.lower(Job.company).like(pattern),
                func.lower(func.coalesce(Job.description, "")).like(pattern),
            )
        )

    if location:
        loc_pattern = f"%{location.strip().lower()}%"
        stmt = stmt.where(func.lower(func.coalesce(Job.location, "")).like(loc_pattern))

    if job_type:
        stmt = stmt.where(func.lower(Job.job_type) == job_type.strip().lower())

    if work_mode:
        stmt = stmt.where(func.lower(Job.work_mode) == work_mode.strip().lower())

    if experience_level:
        stmt = stmt.where(
            func.lower(Job.experience_level) == experience_level.strip().lower()
        )

    if sort == "oldest":
        stmt = stmt.order_by(asc(Job.posted_at), asc(Job.created_at))
    elif sort == "title":
        stmt = stmt.order_by(asc(func.lower(Job.title)))
    elif sort == "company":
        stmt = stmt.order_by(asc(func.lower(Job.company)))
    else:
        stmt = stmt.order_by(desc(Job.posted_at), desc(Job.created_at))

    # Execute skill filter portably across SQLite and PostgreSQL JSON columns
    rows = db.execute(stmt).scalars().all()
    if skill:
        target = skill.strip().lower()
        rows = [
            job
            for job in rows
            if any(target in str(s).lower() for s in (job.required_skills or []))
        ]

    total = len(rows)
    total_pages = max(1, math.ceil(total / limit)) if total > 0 else 1
    offset = (page - 1) * limit
    page_items = rows[offset : offset + limit]
    return page_items, total, total_pages


def get_job_by_id(
    db: Session, job_id: uuid.UUID, *, active_only: bool = True
) -> Optional[Job]:
    stmt = (
        select(Job)
        .options(selectinload(Job.source))
        .where(Job.id == job_id)
    )
    if active_only:
        for clause in _active_clause():
            stmt = stmt.where(clause)
    return db.execute(stmt).scalar_one_or_none()


def get_filter_options(db: Session) -> Dict[str, List[str]]:
    stmt = select(Job).options(selectinload(Job.source))
    for clause in _active_clause():
        stmt = stmt.where(clause)
    jobs = db.execute(stmt).scalars().all()

    locations = sorted({j.location for j in jobs if j.location}, key=str.lower)
    job_types = sorted({j.job_type for j in jobs if j.job_type}, key=str.lower)
    work_modes = sorted({j.work_mode for j in jobs if j.work_mode}, key=str.lower)
    experience_levels = sorted(
        {j.experience_level for j in jobs if j.experience_level}, key=str.lower
    )
    sources = sorted({j.source_name for j in jobs if j.source_name}, key=str.lower)
    skills = sorted(
        {str(s).strip() for j in jobs for s in (j.required_skills or []) if str(s).strip()},
        key=str.lower,
    )

    return {
        "locations": locations,
        "job_types": job_types,
        "work_modes": work_modes,
        "experience_levels": experience_levels,
        "skills": skills,
        "sources": sources,
    }


def list_sources(db: Session) -> List[JobSource]:
    stmt = select(JobSource).order_by(asc(func.lower(JobSource.name)))
    return list(db.execute(stmt).scalars().all())
