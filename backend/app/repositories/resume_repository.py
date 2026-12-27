import uuid
from typing import Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import Resume


def get_primary_by_user_id(db: Session, user_id: uuid.UUID) -> Optional[Resume]:
    stmt = (
        select(Resume)
        .where(Resume.user_id == user_id, Resume.is_primary.is_(True))
        .order_by(Resume.uploaded_at.desc())
    )
    return db.execute(stmt).scalars().first()


def create_or_replace_primary(
    db: Session,
    *,
    user_id: uuid.UUID,
    file_name: str,
    storage_path: str,
    file_size_bytes: int,
    extracted_text: str,
    parsed_skills: List[str],
    parsed_data: Dict,
) -> Tuple[Resume, List[str]]:
    """Save a new primary resume and remove any previous records for this user.

    Returns ``(new_resume, old_storage_paths_to_delete)``.
    """
    existing_stmt = select(Resume).where(Resume.user_id == user_id)
    existing_resumes = db.execute(existing_stmt).scalars().all()
    old_paths = [r.storage_path for r in existing_resumes if r.storage_path]

    for old_resume in existing_resumes:
        db.delete(old_resume)

    new_resume = Resume(
        user_id=user_id,
        file_name=file_name,
        storage_path=storage_path,
        file_size_bytes=file_size_bytes,
        extracted_text=extracted_text,
        parsed_skills=parsed_skills,
        parsed_data=parsed_data,
        is_primary=True,
    )
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)
    return new_resume, old_paths


def delete_user_resumes(db: Session, user_id: uuid.UUID) -> List[str]:
    """Delete all resume records for a user and return stored file paths."""
    existing_stmt = select(Resume).where(Resume.user_id == user_id)
    existing_resumes = db.execute(existing_stmt).scalars().all()
    old_paths = [r.storage_path for r in existing_resumes if r.storage_path]

    for resume in existing_resumes:
        db.delete(resume)

    db.commit()
    return old_paths
