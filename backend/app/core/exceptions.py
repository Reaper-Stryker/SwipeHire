from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.responses import error_response


def register_exception_handlers(app: FastAPI) -> None:
    """Register standard JSON error handlers matching docs/api_contracts.md."""

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
        return error_response(
            message=str(exc.detail),
            code=f"HTTP_{exc.status_code}",
            status_code=exc.status_code,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ):
        return error_response(
            message="Request validation failed",
            code="VALIDATION_ERROR",
            details=jsonable_encoder(exc.errors()),
            status_code=422,
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception):
        return error_response(
            message="An unexpected server error occurred",
            code="INTERNAL_SERVER_ERROR",
            details=str(exc) if app.debug else None,
            status_code=500,
        )
