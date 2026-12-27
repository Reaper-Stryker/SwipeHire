import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.user import User, UserProfile
from app.schemas.auth import UserProfileUpdateRequest


def get_by_email(db: Session, email: str) -> Optional[User]:
    stmt = (
        select(User)
        .options(selectinload(User.profile))
        .where(User.email == email.strip().lower())
    )
    return db.execute(stmt).scalar_one_or_none()


def get_by_id(db: Session, user_id: uuid.UUID) -> Optional[User]:
    stmt = select(User).options(selectinload(User.profile)).where(User.id == user_id)
    return db.execute(stmt).scalar_one_or_none()


def create_user(
    db: Session,
    *,
    full_name: str,
    email: str,
    hashed_password: str,
) -> User:
    user = User(
        full_name=full_name,
        email=email.strip().lower(),
        hashed_password=hashed_password,
        is_active=True,
    )
    profile = UserProfile(user=user)
    db.add(user)
    db.add(profile)
    db.commit()
    db.refresh(user)
    return user


def update_user_and_profile(
    db: Session,
    user: User,
    payload: UserProfileUpdateRequest,
) -> User:
    managed_user = get_by_id(db, user.id)
    if managed_user is None:
        managed_user = db.merge(user)

    if payload.full_name is not None:
        managed_user.full_name = payload.full_name.strip()

    if managed_user.profile is None:
        managed_user.profile = UserProfile(user_id=managed_user.id)
        db.add(managed_user.profile)

    for field in (
        "headline",
        "location",
        "experience_level",
        "preferred_roles",
        "preferred_locations",
        "skills",
        "bio",
    ):
        value = getattr(payload, field)
        if value is not None:
            setattr(managed_user.profile, field, value)

    db.commit()
    db.refresh(managed_user)
    return managed_user
