from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.responses import success_response
from app.database.session import get_db
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth_service

router = APIRouter()


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    data = auth_service.register_user(db, payload)
    return success_response(
        message="User registered successfully",
        data=data,
        status_code=status.HTTP_201_CREATED,
    )


@router.post("/login", summary="Authenticate user and issue JWT access token")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    data = auth_service.authenticate_user(db, payload)
    return success_response(
        message="Login successful",
        data=data,
        status_code=status.HTTP_200_OK,
    )
