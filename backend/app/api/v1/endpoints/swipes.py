from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.core.responses import success_response
from app.database.session import get_db
from app.models.interaction import SwipeAction
from app.models.user import User
from app.repositories.job_repository import require_active_job
from app.schemas.interaction import SwipeCreateRequest
from app.services.matching import match_score

router = APIRouter()


@router.get("", summary="List the authenticated user's swipe history")
def list_swipes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    actions = (db.query(SwipeAction).options(joinedload(SwipeAction.job))
               .filter(SwipeAction.user_id == current_user.id)
               .order_by(SwipeAction.created_at.asc(), SwipeAction.id.asc()).all())
    return success_response(message="Swipe history retrieved.", data={"items": [
        {"job_id": str(action.job_id), "direction": action.direction,
         "created_at": action.created_at.isoformat() if action.created_at else None,
         "job_title": action.job.title if action.job else None}
        for action in actions
    ]})


@router.post("", status_code=status.HTTP_201_CREATED, summary="Record or update a swipe")
def record_swipe(
    payload: SwipeCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = require_active_job(db, payload.job_id)
    swipe = db.query(SwipeAction).filter_by(user_id=current_user.id, job_id=payload.job_id).first()
    if swipe is None:
        swipe = SwipeAction(
            user_id=current_user.id, job_id=job.id, direction=payload.direction,
            match_score=match_score(db, current_user, job),
        )
        db.add(swipe)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            swipe = db.query(SwipeAction).filter_by(user_id=current_user.id, job_id=payload.job_id).first()
            if swipe is None:
                raise
    if swipe.direction != payload.direction:
        swipe.direction = payload.direction
        swipe.match_score = match_score(db, current_user, job)
        swipe.created_at = datetime.now(timezone.utc)
        db.commit()
    db.refresh(swipe)
    return success_response(message="Swipe saved.", data={"swipe_id": str(swipe.id), "job_id": str(swipe.job_id), "direction": swipe.direction}, status_code=201)


@router.delete("/{job_id}", summary="Undo the authenticated user's swipe for a job")
def undo_swipe(
    job_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    swipe = db.query(SwipeAction).filter_by(user_id=current_user.id, job_id=job_id).first()
    if swipe is None:
        return success_response(message="No swipe record found for this job.", data={"swipe_id": None, "direction": None})
    swipe_id, direction = str(swipe.id), swipe.direction
    db.delete(swipe)
    db.commit()
    return success_response(message="Swipe undone.", data={"swipe_id": swipe_id, "direction": direction})


@router.get("/summary", summary="Get authenticated user's swipe statistics")
def swipe_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(SwipeAction.direction, func.count(SwipeAction.id)).filter(
        SwipeAction.user_id == current_user.id
    ).group_by(SwipeAction.direction).all()
    counts = {direction: count for direction, count in rows}
    likes, passes = int(counts.get("right", 0)), int(counts.get("left", 0))
    return success_response(message="Swipe statistics retrieved.", data={
        "like_count": likes, "pass_count": passes, "total_count": likes + passes,
    })
