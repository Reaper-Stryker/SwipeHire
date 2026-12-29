from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.core.responses import success_response
from app.database.session import get_db
from app.models.interaction import Application
from app.models.job import Job
from app.models.user import User
from app.repositories.job_repository import require_active_job, serialize_job
from app.schemas.interaction import ApplicationCreateRequest, ApplicationUpdateRequest
from app.services.matching import match_score

router = APIRouter()
VALID_STATUSES = ("saved", "applied", "interviewing", "offer", "rejected")


def _serialize(application: Application) -> dict:
    return {
        "id": str(application.id), "job_id": str(application.job_id),
        "status": "saved" if application.status == "interested" else application.status, "notes": application.notes,
        "match_score": application.match_score,
        "applied_at": application.applied_at.isoformat() if application.applied_at else None,
        "created_at": application.created_at.isoformat() if application.created_at else None,
        "updated_at": application.updated_at.isoformat() if application.updated_at else None,
        "job": serialize_job(application.job, include_description=False) if application.job else None,
    }


@router.post("", status_code=status.HTTP_201_CREATED, summary="Save a job to the application tracker")
def create_application(
    payload: ApplicationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = require_active_job(db, payload.job_id)
    existing = db.query(Application).filter_by(user_id=current_user.id, job_id=payload.job_id).first()
    if existing:
        raise HTTPException(status_code=409, detail="This job is already in your tracker.")
    application = Application(
        user_id=current_user.id, job=job, status=payload.status, notes=payload.notes,
        match_score=match_score(db, current_user, job),
    )
    if application.status == "applied":
        application.applied_at = datetime.now(timezone.utc)
    db.add(application)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if db.query(Application).filter_by(user_id=current_user.id, job_id=payload.job_id).first():
            raise HTTPException(status_code=409, detail="This job is already in your tracker.") from exc
        raise
    db.refresh(application)
    return success_response(message="Application saved.", data=_serialize(application), status_code=201)


@router.get("", summary="List the authenticated user's tracked jobs")
def list_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (db.query(Application).options(joinedload(Application.job).joinedload(Job.source))
             .filter(Application.user_id == current_user.id)
             .order_by(Application.updated_at.desc(), Application.created_at.desc()).all())
    counts = {key: 0 for key in VALID_STATUSES}
    for item in items:
        key = "saved" if item.status == "interested" else item.status
        counts[key] = counts.get(key, 0) + 1
    return success_response(message="Applications retrieved successfully.", data={
        "items": [_serialize(item) for item in items], "status_counts": counts, "total": len(items),
    })


@router.patch("/{application_id}", summary="Update a tracked application's status or notes")
def update_application(
    application_id: UUID,
    payload: ApplicationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    application = (db.query(Application).options(joinedload(Application.job).joinedload(Job.source))
                   .filter(Application.id == application_id, Application.user_id == current_user.id).first())
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found.")
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=422, detail="Provide a status or notes update.")
    if "status" in updates and updates["status"] is None:
        raise HTTPException(status_code=422, detail="Status cannot be null.")
    if updates.get("status") == "applied" and application.applied_at is None:
        application.applied_at = datetime.now(timezone.utc)
    for key, value in updates.items():
        setattr(application, key, value)
    db.commit()
    db.refresh(application)
    return success_response(message="Application updated.", data=_serialize(application))
