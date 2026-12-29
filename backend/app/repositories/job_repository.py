from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import func, or_, select, exists
from sqlalchemy.orm import Session, joinedload

from app.models.interaction import SwipeAction
from app.models.job import Job, JobSource


def _active_query(db: Session, active_only: bool):
    query = db.query(Job).options(joinedload(Job.source))
    if active_only:
        now = datetime.now(timezone.utc)
        query = query.filter(
            Job.is_active.is_(True),
            or_(Job.expires_at.is_(None), Job.expires_at > now),
        )
    return query


def _exclude_swipes(query, user_id: UUID):
    swiped = select(SwipeAction.job_id).where(SwipeAction.user_id == user_id)
    return query.filter(~Job.id.in_(swiped))


def eligible_jobs(db: Session, user_id: UUID):
    return _exclude_swipes(_active_query(db, True), user_id).all()


def list_jobs(
    db: Session,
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
    user_id: Optional[UUID] = None,
):
    query = _active_query(db, active_only)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(or_(Job.title.ilike(pattern), Job.company.ilike(pattern), Job.description.ilike(pattern)))
    if location:
        query = query.filter(Job.location.ilike(f"%{location.strip()}%"))
    if skill:
        if db.get_bind().dialect.name == "postgresql":
            values = func.json_array_elements_text(Job.required_skills).table_valued("value")
        else:
            values = func.json_each(Job.required_skills).table_valued("value")
        query = query.filter(exists(select(1).select_from(values).where(
            func.lower(values.c.value) == skill.strip().lower()
        )))
    if job_type:
        query = query.filter(Job.job_type == job_type)
    if work_mode:
        query = query.filter(Job.work_mode == work_mode)
    if experience_level:
        query = query.filter(Job.experience_level == experience_level)
    if user_id is not None:
        query = _exclude_swipes(query, user_id)

    total = query.count()
    ordering = {
        "newest": Job.posted_at.desc().nullslast(),
        "oldest": Job.posted_at.asc().nullslast(),
        "title": Job.title.asc(),
        "company": Job.company.asc(),
    }.get(sort, Job.posted_at.desc().nullslast())
    items = query.order_by(ordering, Job.id.asc()).offset((page - 1) * limit).limit(limit).all()
    return items, total, max(1, (total + limit - 1) // limit)


def get_filter_options(db: Session) -> dict:
    jobs = _active_query(db, True).with_entities(
        Job.location, Job.job_type, Job.work_mode, Job.experience_level, Job.required_skills,
    ).all()
    return {
        "locations": sorted({job.location for job in jobs if job.location}),
        "job_types": sorted({job.job_type for job in jobs if job.job_type}),
        "work_modes": sorted({job.work_mode for job in jobs if job.work_mode}),
        "experience_levels": sorted({job.experience_level for job in jobs if job.experience_level}),
        "skills": sorted({str(skill) for job in jobs for skill in (job.required_skills or []) if skill}),
    }


def serialize_job(job: Job, include_description: bool = True) -> dict:
    data = {
        "id": str(job.id), "external_id": job.external_id, "content_hash": job.content_hash,
        "title": job.title, "company": job.company,
        "location": job.location, "job_type": job.job_type,
        "experience_level": job.experience_level, "work_mode": job.work_mode,
        "is_remote": job.is_remote, "salary_range": job.salary_range,
        "required_skills": job.required_skills or [], "apply_url": job.apply_url,
        "source_url": job.source_url, "source_name": job.source_name,
        "attribution_text": job.source.attribution_text if job.source else None,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
        "expires_at": job.expires_at.isoformat() if job.expires_at else None,
        "created_at": job.created_at.isoformat() if job.created_at else None,
    }
    if include_description:
        data["description"] = job.description
    return data


def get_job_by_id(db: Session, job_id: UUID, active_only: bool = True) -> Optional[Job]:
    return _active_query(db, active_only).filter(Job.id == job_id).first()


def require_active_job(db: Session, job_id: UUID) -> Job:
    job = get_job_by_id(db, job_id, active_only=False)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    expires = job.expires_at
    if expires and expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if not job.is_active or (expires and expires <= datetime.now(timezone.utc)):
        raise HTTPException(status_code=422, detail="Job is no longer active or has expired.")
    return job


def list_sources(db: Session):
    return db.query(JobSource).order_by(JobSource.name.asc()).all()


def serialize_job_source_public(source: JobSource) -> dict:
    return {
        "id": str(source.id), "name": source.name, "source_type": source.source_type,
        "base_url": source.base_url, "attribution_text": source.attribution_text,
        "is_active": source.is_active,
        "last_synced_at": source.last_synced_at.isoformat() if source.last_synced_at else None,
        "last_sync_status": source.last_sync_status,
    }


def serialize_job_source_admin(source: JobSource) -> dict:
    return {**serialize_job_source_public(source), "last_sync_error": source.last_sync_error}
