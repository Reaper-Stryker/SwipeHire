from typing import Dict

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories import user_repository
from app.schemas.auth import LoginRequest, RegisterRequest


def serialize_user(user: User) -> Dict:
    profile = user.profile
    return {
        "id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "profile": {
            "headline": profile.headline if profile else None,
            "location": profile.location if profile else None,
            "experience_level": profile.experience_level if profile else None,
            "preferred_roles": profile.preferred_roles if profile else [],
            "preferred_locations": profile.preferred_locations if profile else [],
            "skills": profile.skills if profile else [],
            "bio": profile.bio if profile else None,
        },
    }


def register_user(db: Session, payload: RegisterRequest) -> Dict:
    existing = user_repository.get_by_email(db, payload.email)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = user_repository.create_user(
        db,
        full_name=payload.full_name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    access_token = create_access_token(
        subject=str(user.id),
        extra_claims={"email": user.email},
    )
    return {
        "id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "access_token": access_token,
        "token_type": "bearer",
    }


def authenticate_user(db: Session, payload: LoginRequest) -> Dict:
    user = user_repository.get_by_email(db, payload.email)
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    access_token = create_access_token(
        subject=str(user.id),
        extra_claims={"email": user.email},
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "full_name": user.full_name,
            "email": user.email,
        },
    }
