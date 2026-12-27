from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.responses import success_response
from app.database.session import get_db
from app.models.user import User
from app.services import resume_service

router = APIRouter()


@router.post(
    "/upload",
    status_code=status.HTTP_201_CREATED,
    summary="Upload and parse a PDF resume",
)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = await resume_service.upload_and_parse_resume(
        db=db,
        user_id=current_user.id,
        file=file,
    )
    return success_response(
        message="Resume uploaded and parsed successfully",
        data=data,
        status_code=status.HTTP_201_CREATED,
    )


@router.get("/me", summary="Get current user's resume metadata")
def get_my_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = resume_service.get_current_user_resume(db, current_user.id)
    return success_response(
        message="Resume fetched successfully",
        data=resume_service.serialize_resume(resume),
    )


@router.get("/me/parsed", summary="Get extracted/parsed data for current user's resume")
def get_my_parsed_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = resume_service.get_current_user_resume(db, current_user.id)
    return success_response(
        message="Parsed resume fetched successfully",
        data=resume_service.serialize_parsed_resume(resume),
    )


@router.delete("/me", summary="Delete current user's resume")
def delete_my_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume_service.delete_current_user_resume(db, current_user.id)
    return success_response(
        message="Resume deleted successfully",
        data={"deleted": True},
    )
