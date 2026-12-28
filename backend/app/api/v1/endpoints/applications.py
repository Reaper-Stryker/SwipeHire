from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.core.deps import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.interaction import Application
from app.database.session import get_db

router = APIRouter()


@router.post(
    "",
    summary="Track a job application (save as interested, applied, interviewing, offer, or rejected)",
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    job_id: str,
    status: str = "interested",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Track a job application for the current user.

    Status options: interested, applied, interviewing, offer, rejected
    """
    # Check for duplicate application
    existing = db.query(Application).filter(
        Application.user_id == current_user.id,
        Application.job_id == job_id,
    ).first()

    if existing:
        # Update existing application status
        existing.status = status
        db.commit()
        db.refresh(existing)
        application = existing
    else:
        # Create new application
        application = Application(
            user_id=current_user.id,
            job_id=job_id,
            status=status,
        )
        db.add(application)
        db.commit()
        db.refresh(application)

    return success_response(
        message="Application tracked successfully",
        data={
            "id": str(application.id),
            "job_id": str(application.job_id),
            "status": application.status,
            "created_at": application.created_at.isoformat() if application.created_at else None,
        },
    )


@router.get(
    "",
    summary="List user's tracked job applications",
)
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all job applications for the current user."""
    applications = db.query(Application).filter(
        Application.user_id == current_user.id
    ).all()

    status_counts = {}
    for app in applications:
        s = app.status
        status_counts[s] = status_counts.get(s, 0) + 1

    return success_response(
        message="Applications retrieved successfully",
        data={
            "items": [
                {
                    "id": str(app.id),
                    "job_id": str(app.job_id),
                    "status": app.status,
                    "created_at": app.created_at.isoformat() if app.created_at else None,
                }
                for app in applications
            ],
            "status_counts": status_counts,
            "total": len(applications),
        },
    )


@router.patch(
    "/{application_id}",
    summary="Update application status",
)
def update_application(
    application_id: str,
    new_status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the status of a job application."""
    application = db.query(Application).filter(
        Application.id == application_id,
        Application.user_id == current_user.id,
    ).first()

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found.",
        )

    application.status = new_status
    db.commit()
    db.refresh(application)

    return success_response(
        message="Application status updated successfully",
        data={
            "id": str(application.id),
            "status": application.status,
        },
    )
