"""Idempotent job ingestion, deduplication, update, and lifecycle management."""

from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.job import Job, JobSource
from app.services.job_ingestion.base import (
    JobNormalizationError,
    JobSourceAdapter,
    NormalizedJob,
    SourceConfig,
    SourceSyncResult,
    normalize_job_record,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def get_or_create_source(db: Session, config: SourceConfig) -> JobSource:
    stmt = select(JobSource).where(JobSource.name == config.name)
    source = db.execute(stmt).scalar_one_or_none()
    if source is None:
        source = JobSource(
            name=config.name,
            base_url=config.base_url,
            source_type=config.source_type,
            attribution_text=config.attribution_text,
            is_active=True,
        )
        db.add(source)
        db.flush()
    else:
        if config.base_url and source.base_url != config.base_url:
            source.base_url = config.base_url
        if config.attribution_text and source.attribution_text != config.attribution_text:
            source.attribution_text = config.attribution_text
        if config.source_type and source.source_type != config.source_type:
            source.source_type = config.source_type
    return source


def _find_existing_job(
    db: Session, source_id, normalized: NormalizedJob
) -> Optional[Job]:
    """Find an existing listing using safe deduplication precedence."""
    if normalized.external_id:
        stmt = select(Job).where(
            Job.source_id == source_id,
            Job.external_id == normalized.external_id,
        )
        existing = db.execute(stmt).scalar_one_or_none()
        if existing is not None:
            return existing

    # Content hash match within the same source
    stmt = select(Job).where(
        Job.source_id == source_id,
        Job.content_hash == normalized.content_hash,
    )
    existing = db.execute(stmt).scalars().first()
    if existing is not None:
        return existing

    # Supplementary exact match on normalized (title, company, location)
    if normalized.location:
        stmt = select(Job).where(
            Job.source_id == source_id,
            func.lower(Job.title) == normalized.title.lower(),
            func.lower(Job.company) == normalized.company.lower(),
            func.lower(Job.location) == normalized.location.lower(),
        )
    else:
        stmt = select(Job).where(
            Job.source_id == source_id,
            func.lower(Job.title) == normalized.title.lower(),
            func.lower(Job.company) == normalized.company.lower(),
            Job.location.is_(None),
        )
    return db.execute(stmt).scalars().first()


def _apply_updates(existing: Job, normalized: NormalizedJob) -> bool:
    """Update changed fields on an existing job record. Returns True if modified."""
    fields = (
        "title",
        "company",
        "description",
        "required_skills",
        "location",
        "job_type",
        "experience_level",
        "work_mode",
        "is_remote",
        "salary_range",
        "apply_url",
        "source_url",
        "source_name",
        "content_hash",
        "posted_at",
        "expires_at",
        "is_active",
    )
    changed = False
    for field in fields:
        new_value = getattr(normalized, field)
        old_value = getattr(existing, field)
        if old_value != new_value:
            setattr(existing, field, new_value)
            changed = True

    if normalized.external_id and not existing.external_id:
        existing.external_id = normalized.external_id
        changed = True
    return changed


def ingest_from_adapter(
    db: Session,
    adapter: JobSourceAdapter,
    *,
    deactivate_missing: bool = False,
) -> SourceSyncResult:
    """Ingest jobs from one adapter safely without affecting other sources."""
    source = get_or_create_source(db, adapter.source)
    result = SourceSyncResult(
        source_name=source.name,
        source_type=source.source_type,
        status="success",
    )

    try:
        raw_jobs = adapter.fetch_jobs()
    except Exception as exc:
        source.last_sync_status = "failed"
        source.last_sync_error = str(exc)[:1000]
        source.last_synced_at = _utc_now()
        db.commit()
        result.status = "failed"
        result.errors.append(str(exc))
        return result

    seen_job_ids = set()
    for idx, raw in enumerate(raw_jobs):
        try:
            normalized = normalize_job_record(raw, source_name=source.name)
        except JobNormalizationError as exc:
            result.invalid += 1
            result.errors.append(f"Row {idx}: {exc}")
            continue

        existing = _find_existing_job(db, source.id, normalized)
        if existing is None:
            new_job = Job(
                source_id=source.id,
                source_name=normalized.source_name,
                external_id=normalized.external_id,
                content_hash=normalized.content_hash,
                title=normalized.title,
                company=normalized.company,
                location=normalized.location,
                job_type=normalized.job_type,
                experience_level=normalized.experience_level,
                work_mode=normalized.work_mode,
                is_remote=normalized.is_remote,
                salary_range=normalized.salary_range,
                description=normalized.description,
                required_skills=normalized.required_skills,
                apply_url=normalized.apply_url,
                source_url=normalized.source_url,
                is_active=normalized.is_active,
                posted_at=normalized.posted_at,
                expires_at=normalized.expires_at,
            )
            db.add(new_job)
            db.flush()
            seen_job_ids.add(new_job.id)
            result.created += 1
        else:
            seen_job_ids.add(existing.id)
            if _apply_updates(existing, normalized):
                result.updated += 1
            else:
                result.skipped += 1

    # Optionally deactivate active listings no longer present in a complete snapshot
    if deactivate_missing and result.invalid == 0:
        active_jobs_stmt = select(Job).where(
            Job.source_id == source.id,
            Job.is_active.is_(True),
        )
        for job in db.execute(active_jobs_stmt).scalars().all():
            if job.id not in seen_job_ids:
                job.is_active = False
                result.deactivated += 1

    # Ensure expired jobs are marked inactive without deleting historical rows
    now = _utc_now()
    expired_stmt = select(Job).where(
        Job.source_id == source.id,
        Job.is_active.is_(True),
        Job.expires_at.is_not(None),
        Job.expires_at <= now,
    )
    for expired_job in db.execute(expired_stmt).scalars().all():
        expired_job.is_active = False
        result.deactivated += 1

    source.last_synced_at = now
    if result.invalid > 0:
        source.last_sync_status = "partial"
        source.last_sync_error = f"{result.invalid} invalid record(s) skipped."
        result.status = "partial"
    else:
        source.last_sync_status = "success"
        source.last_sync_error = None
        result.status = "success"

    db.commit()
    return result


def ingest_multiple(
    db: Session,
    adapters: List[JobSourceAdapter],
) -> Tuple[List[SourceSyncResult], Dict[str, int]]:
    """Run multiple adapters independently so one failure never stops the rest."""
    results: List[SourceSyncResult] = []
    totals = {"created": 0, "updated": 0, "skipped": 0, "invalid": 0, "deactivated": 0}

    for adapter in adapters:
        res = ingest_from_adapter(db, adapter)
        results.append(res)
        for key in totals:
            totals[key] += getattr(res, key)

    return results, totals
