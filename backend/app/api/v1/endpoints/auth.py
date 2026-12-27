from fastapi import APIRouter, status

from app.core.responses import error_response
from app.schemas.auth import LoginRequest, RegisterRequest

router = APIRouter()


@router.post("/register", summary="Register a new user (placeholder)")
def register(payload: RegisterRequest):
    return error_response(
        message="Register endpoint is not implemented yet (feature/backend).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )


@router.post("/login", summary="Authenticate user & issue JWT (placeholder)")
def login(payload: LoginRequest):
    return error_response(
        message="Login endpoint is not implemented yet (feature/backend).",
        code="NOT_IMPLEMENTED",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
