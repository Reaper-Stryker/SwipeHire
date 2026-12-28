from fastapi import APIRouter, Depends, status
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import exists, func

from app.core.deps import get_current_user
from app.core.responses import success_response, error_response
from app.models.user import User
from app.models.job import Job
from app.models.swipe_action import SwipeAction
from app.schemas.interaction import SwipeCreateRequest
from app.db.session import get_db

router = APIRouter()


@router.post(
    "",
    summary="Record a swipe action (like or pass)",
    status_code=status.HTTP_201_CREATED,
)
def record_swipe(
    payload: SwipeCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record a user's swipe action (like or pass) on a job.
    
    - Requires JWT authentication
    - Validates job exists and is active/non-expired
    - Prevents duplicate swipes from the same user
    - Associates swipe with the authenticated user
    - Updates existing swipe if action changes (like -> pass or pass -> like)
    """
    # Validate job exists and is active/non-expired
    job = db.query(Job).filter(Job.id == payload.job_id).first()
    if not job:
        return error_response(
            message="Job not found.",
            code="JOB_NOT_FOUND",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    
    # Check job is active and not expired
    now = datetime.now(timezone.utc)
    is_active = job.is_active
    is_expired = job.expires_at is not None and job.expires_at <= now
    if not is_active or is_expired:
        return error_response(
            message="Job is no longer active or has expired.",
            code="JOB_NOT_ACTIVE",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    
    # Check for existing swipe from this user on this job
    existing = db.query(SwipeAction).filter(
        SwipeAction.user_id == current_user.id,
        SwipeAction.job_id == payload.job_id,
    ).first()
    
    if existing:
        # User already swiped this job - update the action if changed
        if existing.action != payload.action:
            existing.action = payload.action
            db.commit()
            db.refresh(existing)
            return success_response(
                data={"swipe_id": str(existing.id), "action": existing.action},
                message="Swipe action updated.",
            )
        # Same action - return existing (idempotent)
        return success_response(
            data={"swipe_id": str(existing.id), "action": existing.action},
            message="You have already swiped this job.",
        )
    
    # Create new swipe action
    new_swipe = SwipeAction(
        user_id=current_user.id,
        job_id=payload.job_id,
        action=payload.action,
    )
    db.add(new_swipe)
    db.commit()
    db.refresh(new_swipe)
    
    return success_response(
        data={"swipe_id": str(new_swipe.id), "action": new_swipe.action},
        message="Swipe action recorded.",
    )


@router.delete(
    "/{job_id}",
    summary="Undo a user's swipe action",
    status_code=status.HTTP_200_OK,
)
def undo_swipe(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Undo (delete) the authenticated user's swipe for a specific job.
    
    - Only deletes the authenticated user's own swipe
    - Handles repeated undo requests safely (idempotent)
    - Returns consistent response if no swipe exists
    """
    # Find the user's swipe for this job
    swipe = db.query(SwipeAction).filter(
        SwipeAction.user_id == current_user.id,
        SwipeAction.job_id == job_id,
    ).first()
    
    if swipe is None:
        # No swipe exists - return idempotent response
        return success_response(
            data={"swipe_id": None, "action": None},
            message="No swipe record found for this job.",
        )
    
    # Delete the user's swipe
    db.delete(swipe)
    db.commit()
    
    return success_response(
        data={"swipe_id": str(swipe.id), "action": swipe.action},
        message="Swipe action undone.",
    )


@router.get(
    "/summary",
    summary="Get authenticated user's swipe statistics",
)
def swipe_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the authenticated user's swipe statistics.
    
    - like_count: number of likes
    - pass_count: number of passes
    - total_count: like_count + pass_count
    - User-scoped only (never exposes other users' statistics)
    """
    # Use SQL aggregation - do not load every swipe into Python
    like_count = db.query(func.count(SwipeAction.id)).filter(
        SwipeAction.user_id == current_user.id,
        SwipeAction.action == "like",
    ).scalar_one()
    
    pass_count = db.query(func.count(SwipeAction.id)).filter(
        SwipeAction.user_id == current_user.id,
        SwipeAction.action == "pass",
    ).scalar_one()
    
    total_count = like_count + pass_count
    
    return success_response(
        data={
            "like_count": int(like_count),
            "pass_count": int(pass_count),
            "total_count": int(total_count),
        },
        message="Swipe statistics retrieved.",
    )
