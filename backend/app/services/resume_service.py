from pathlib import Path
import re
import sys
from typing import Dict, Optional
import uuid

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

# Ensure the monorepo root is importable when running inside backend/
_REPO_ROOT = str(Path(__file__).resolve().parents[3])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from ai_engine.resume_parser import (  # noqa: E402
    EmptyPDFError,
    MalformedPDFError,
    PDFExtractionError,
    extract_text_from_pdf_bytes,
    parse_resume_text,
)
from app.config import settings  # noqa: E402
from app.models.user import Resume  # noqa: E402
from app.repositories import resume_repository  # noqa: E402

_PDF_SIGNATURE = b"%PDF-"
_ALLOWED_MIME_TYPES = {"application/pdf"}
_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._ -]+")


def _get_upload_root() -> Path:
    """Resolve the private upload directory outside any public static folder."""
    raw_dir = Path(settings.upload_dir)
    if raw_dir.is_absolute():
        upload_root = raw_dir.resolve()
    else:
        backend_root = Path(__file__).resolve().parents[2]
        upload_root = (backend_root / raw_dir).resolve()
    upload_root.mkdir(parents=True, exist_ok=True)
    return upload_root


def _resolve_safe_storage_path(upload_root: Path, server_filename: str) -> Path:
    """Build a storage path and guard against directory traversal."""
    candidate = (upload_root / server_filename).resolve()
    if candidate.parent != upload_root:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid storage path.",
        )
    return candidate


def _sanitize_display_filename(original_name: Optional[str]) -> str:
    """Keep only a safe display basename (never used as the storage path)."""
    base = Path(original_name or "resume.pdf").name
    cleaned = _SAFE_NAME_RE.sub("_", base).strip()
    if not cleaned:
        cleaned = "resume.pdf"
    if not cleaned.lower().endswith(".pdf"):
        cleaned = f"{cleaned}.pdf"
    return cleaned[:255]


def _remove_file_safely(storage_path: str) -> None:
    """Best-effort removal of a previously stored file inside upload_dir."""
    if not storage_path:
        return
    try:
        upload_root = _get_upload_root()
        target = Path(storage_path).resolve()
        if target.is_file() and upload_root in target.parents:
            target.unlink(missing_ok=True)
    except OSError:
        pass


def serialize_resume(resume: Resume) -> Dict:
    parsed_data = resume.parsed_data or {}
    return {
        "id": str(resume.id),
        "file_name": resume.file_name,
        "file_size_bytes": resume.file_size_bytes,
        "parsed_skills": resume.parsed_skills or [],
        "extraction_method": parsed_data.get("extraction_method", "rule_based"),
        "is_ai_extracted": bool(parsed_data.get("is_ai_extracted", False)),
        "is_primary": resume.is_primary,
        "uploaded_at": resume.uploaded_at.isoformat() if resume.uploaded_at else None,
        "has_extracted_text": bool(resume.extracted_text),
    }


def serialize_parsed_resume(resume: Resume) -> Dict:
    parsed_data = resume.parsed_data or {}
    return {
        "id": str(resume.id),
        "file_name": resume.file_name,
        "uploaded_at": resume.uploaded_at.isoformat() if resume.uploaded_at else None,
        "extraction_method": parsed_data.get("extraction_method", "rule_based"),
        "is_ai_extracted": bool(parsed_data.get("is_ai_extracted", False)),
        "parsed_data": parsed_data,
        "extracted_text": resume.extracted_text or "",
    }


async def upload_and_parse_resume(
    db: Session,
    user_id: uuid.UUID,
    file: UploadFile,
) -> Dict:
    """Validate, store securely, extract text, and parse a user's PDF resume."""
    original_name = file.filename or ""
    if not original_name.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are accepted.",
        )

    content_type = (file.content_type or "").lower().strip()
    if content_type not in _ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid MIME type. Expected application/pdf.",
        )

    max_bytes = settings.max_resume_size_bytes
    content = await file.read(max_bytes + 1)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Resume exceeds the maximum allowed size of {settings.max_resume_size_mb} MB.",
        )

    if not content.startswith(_PDF_SIGNATURE):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file signature. Please upload a genuine PDF file.",
        )

    # Extract and parse in memory BEFORE writing to disk so malformed/empty PDFs
    # are never persisted (and Windows file handles cannot block cleanup).
    try:
        extracted_text = extract_text_from_pdf_bytes(content)
        parsed_data = parse_resume_text(extracted_text)
    except (EmptyPDFError, MalformedPDFError, PDFExtractionError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        )

    parsed_skills = parsed_data.get("skills", [])

    upload_root = _get_upload_root()
    server_filename = f"{user_id.hex}_{uuid.uuid4().hex}.pdf"
    storage_path = _resolve_safe_storage_path(upload_root, server_filename)
    display_name = _sanitize_display_filename(original_name)

    try:
        storage_path.write_bytes(content)
        new_resume, old_paths = resume_repository.create_or_replace_primary(
            db,
            user_id=user_id,
            file_name=display_name,
            storage_path=str(storage_path),
            file_size_bytes=len(content),
            extracted_text=extracted_text,
            parsed_skills=parsed_skills,
            parsed_data=parsed_data,
        )
    except Exception:
        db.rollback()
        _remove_file_safely(str(storage_path))
        raise

    # Only delete previous files AFTER the DB replacement commit succeeded
    for old_path in old_paths:
        if old_path != str(storage_path):
            _remove_file_safely(old_path)

    return {
        **serialize_resume(new_resume),
        "parsed_data": parsed_data,
    }


def get_current_user_resume(db: Session, user_id: uuid.UUID) -> Resume:
    resume = resume_repository.get_primary_by_user_id(db, user_id)
    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume uploaded yet.",
        )
    return resume


def delete_current_user_resume(db: Session, user_id: uuid.UUID) -> None:
    existing = resume_repository.get_primary_by_user_id(db, user_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume found to delete.",
        )

    old_paths = resume_repository.delete_user_resumes(db, user_id)
    for path in old_paths:
        _remove_file_safely(path)
