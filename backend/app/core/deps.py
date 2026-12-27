import uuid
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User
from app.repositories import user_repository

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> User:
    """Validate Bearer JWT token and return the active authenticated ``User``.

    Validates the Authorization header and JWT signature/expiry *before*
    requesting a database session so missing/invalid tokens always return 401
    even when the database is not configured.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized("Authentication credentials were not provided.")

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Access token has expired.")
    except jwt.InvalidTokenError:
        raise _unauthorized("Invalid access token.")

    subject = payload.get("sub")
    try:
        user_id = uuid.UUID(str(subject))
    except (TypeError, ValueError):
        raise _unauthorized("Invalid access token subject.")

    db_override = request.app.dependency_overrides.get(get_db)
    db_gen = db_override() if db_override is not None else get_db()
    db = next(db_gen)
    try:
        user = user_repository.get_by_id(db, user_id)
    finally:
        try:
            next(db_gen)
        except StopIteration:
            pass

    if user is None:
        raise _unauthorized("User not found for this token.")

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require an authenticated administrator account."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges are required for this action.",
        )
    return current_user
