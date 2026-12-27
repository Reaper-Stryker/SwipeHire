from typing import Any, Optional

from pydantic import BaseModel


class ApiResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[Any] = None


class ErrorDetail(BaseModel):
    code: str
    details: Optional[Any] = None


class ApiErrorResponse(BaseModel):
    success: bool = False
    message: str
    error: ErrorDetail
