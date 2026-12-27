from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.responses import success_response
from app.database.session import get_db
from app.models.user import User
from app.repositories import user_repository
from app.schemas.auth import UserProfileUpdateRequest
from app.services import auth_service

router = APIRouter()


@router.get("/me", summary="Get current authenticated user profile")
def get_me(current_user: User = Depends(get_current_user)):
    return success_response(
        message="Profile fetched successfully",
        data=auth_service.serialize_user(current_user),
    )


@router.put("/me", summary="Update current authenticated user profile")
def update_me(
    payload: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    updated_user = user_repository.update_user_and_profile(db, current_user, payload)
    return success_response(
        message="Profile updated successfully",
        data=auth_service.serialize_user(updated_user),
    )
