from datetime import datetime, timezone
import math
from typing import Any, Dict, List, Optional, Tuple
import uuid

from sqlalchemy import String, asc, cast, desc, exists, func, literal_column, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.job import Job, JobSource
from app.models.swipe_action import SwipeAction


def _build_swipe_filter(db: Session, user_id: uuid.UUID):
    """Build a NOT EXISTS clause to exclude jobs the user has already swiped.
    
    Uses SQLAlchemy exists() with a correlated subquery for efficiency.
    Does not load swipe history into the frontend; filtering is purely database-side.
    """
    from uuid import UUID
    if not isinstance(user_id, UUID):
        try:
            user_id = UUID(str(user_id))
        except (ValueError, TypeError):
            return exists().where(False)  # no-op if invalid UUID
    
    return ~exists().where(
        SwipeAction.user_id == user_id,
        SwipeAction.job_id == Job.id,
    )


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
    user_id: Optional[uuid.UUID] = None,
) -> Tuple[List[Job], int, int]:
    conditions = []

    if active_only:
        conditions.extend(_active_clause())

    if search and search.strip():
        pattern = f"%{_escape_like(search.strip().lower())}%"
        conditions.append(
            or_(                func.lower(Job.title).like(pattern, escape="\\"),
                func.lower(Job.company).like(pattern, escape="\\"),
                func.lower(func.coalesce(Job.description, "")).like(pattern, escape="\\"),
            )
        )

    if location and location.strip():
        loc_pattern = f"%{_escape_like(location.strip().lower())}%"
        conditions.append(
            func.lower(func.coalesce(Job.location, "")).like(loc_pattern, escape="\\")
        )

    if job_type and job_type.strip():
        conditions.append(func.lower(Job.job_type) == job_type.strip().lower())

    if work_mode and work_mode.strip():
        conditions.append(func.lower(Job.work_mode) == work_mode.strip().lower())

    if experience_level and experience_level.strip():
        conditions.append(
            func.lower(Job.experience_level) == experience_level.strip().lower()
        )

    if skill and skill.strip():
        conditions.append(_build_skill_filter(db, skill))

    # Build swipe exclusion clause
    swipe_cond = _build_swipe_filter(db, user_id) if user_id else exists().where(False)
    if conditions:
        stmt = select(Job).options(selectinload(Job.source))
        if conditions:
            stmt = stmt.where(*conditions)
        if swipe_cond is not None:
            stmt = stmt.where(swipe_cond)
    else:
        stmt = select(Job).options(selectinload(Job.source))
        if swipe_cond is not None:
            stmt = stmt.where(swipe_cond)

    count_stmt = select(func.count(Job.id))
    if conditions:
        count_stmt = count_stmt.where(*conditions)
    # Apply swipe exclusion to count as well
    if swipe_cond is not None:
        count_stmt = count_stmt.where(swipe_cond)
    now = datetime.now(timezone.utc)
    return (
        Job.is_active.is_(True),
        or_(Job.expires_at.is_(None), Job.expires_at > now),
    )


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _build_skill_filter(db: Session, skill: str):
    """Build a DB-level case-insensitive JSON skill array filter.

    Uses native JSON array expansion on PostgreSQL and SQLite so filtering,
    counting, and pagination stay inside the database without loading all rows.
    """
    pattern = f"%{_escape_like(skill.strip().lower())}%"
    dialect_name = db.bind.dialect.name if db.bind is not None else ""

    if dialect_name == "postgresql":
        elem_tbl = func.json_array_elements_text(Job.required_skills).alias("skill_elem")
        return exists(
            select(1)
            .select_from(elem_tbl)
            .where(func.lower(literal_column("skill_elem.value")).like(pattern, escape="\\"))
        )

    if dialect_name == "sqlite":
        elem_tbl = func.json_each(Job.required_skills).alias("skill_elem")
        return exists(
            select(1)
            .select_from(elem_tbl)
            .where(func.lower(literal_column("skill_elem.value")).like(pattern, escape="\\"))
        )

    # Portable fallback for any other SQL dialect
    return func.lower(cast(Job.required_skills, String)).like(pattern, escape="\\")


def serialize_job_source_public(source: JobSource) -> Dict[str, Any]:
    """Public source metadata without raw internal sync errors."""
    return {
        "id": str(source.id),
        "name": source.name,
        "base_url": source.base_url,
        "source_type": source.source_type,
        "attribution_text": source.attribution_text,
        "is_active": source.is_active,
        "last_synced_at": source.last_synced_at.isoformat() if source.last_synced_at else None,
        "last_sync_status": source.last_sync_status,
    }


def serialize_job_source_admin(source: JobSource) -> Dict[str, Any]:
    """Admin-only source diagnostics including internal sync error details."""
    return {
        **serialize_job_source_public(source),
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
    conditions = []

    if active_only:
        conditions.extend(_active_clause())

    if search and search.strip():
        pattern = f"%{_escape_like(search.strip().lower())}%"
        conditions.append(
            or_(
                func.lower(Job.title).like(pattern, escape="\\"),
                func.lower(Job.company).like(pattern, escape="\\"),
                func.lower(func.coalesce(Job.description, "")).like(pattern, escape="\\"),
            )
        )

    if location and location.strip():
        loc_pattern = f"%{_escape_like(location.strip().lower())}%"
        conditions.append(
            func.lower(func.coalesce(Job.location, "")).like(loc_pattern, escape="\\")
        )

    if job_type and job_type.strip():
        conditions.append(func.lower(Job.job_type) == job_type.strip().lower())

    if work_mode and work_mode.strip():
        conditions.append(func.lower(Job.work_mode) == work_mode.strip().lower())

    if experience_level and experience_level.strip():
        conditions.append(
            func.lower(Job.experience_level) == experience_level.strip().lower()
        )

    if skill and skill.strip():
        conditions.append(_build_skill_filter(db, skill))

    count_stmt = select(func.count(Job.id))
    if conditions:
        count_stmt = count_stmt.where(*conditions)
    total = int(db.execute(count_stmt).scalar_one())
    total_pages = max(1, math.ceil(total / limit)) if total > 0 else 1

    stmt = select(Job).options(selectinload(Job.source))
    if conditions:
        stmt = stmt.where(*conditions)

    if sort == "oldest":
        stmt = stmt.order_by(asc(Job.posted_at), asc(Job.created_at), asc(Job.id))
    elif sort == "title":
        stmt = stmt.order_by(asc(func.lower(Job.title)), asc(Job.id))
    elif sort == "company":
        stmt = stmt.order_by(asc(func.lower(Job.company)), asc(Job.id))
    else:
        stmt = stmt.order_by(desc(Job.posted_at), desc(Job.created_at), desc(Job.id))

    offset = (page - 1) * limit
    stmt = stmt.offset(offset).limit(limit)
    page_items = list(db.execute(stmt).scalars().all())
    return page_items, total, total_pages


def get_job_by_id(
    db: Session, job_id: uuid.UUID, *, active_only: bool = True
) -> Optional[Job]:
    stmt = select(Job).options(selectinload(Job.source)).where(Job.id == job_id)
    if active_only:
        for clause in _active_clause():
            stmt = stmt.where(clause)
    return db.execute(stmt).scalar_one_or_none()


def get_filter_options(db: Session) -> Dict[str, List[str]]:
    stmt = select(
        Job.location,
        Job.job_type,
        Job.work_mode,
        Job.experience_level,
        Job.source_name,
        Job.required_skills,
    )
    for clause in _active_clause():
        stmt = stmt.where(clause)
    rows = db.execute(stmt).all()

    locations = sorted({r.location for r in rows if r.location}, key=str.lower)
    job_types = sorted({r.job_type for r in rows if r.job_type}, key=str.lower)
    work_modes = sorted({r.work_mode for r in rows if r.work_mode}, key=str.lower)
    experience_levels = sorted(
        {r.experience_level for r in rows if r.experience_level}, key=str.lower
    )
    sources = sorted({r.source_name for r in rows if r.source_name}, key=str.lower)
    skills = sorted(
        {str(s).strip() for r in rows for s in (r.required_skills or []) if str(s).strip()},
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
