from collections.abc import Iterable
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_logger
from app.core.response import build_error_response, ValidationErrorItem, ValidationErrorResponse

logger = get_logger(__name__)


class ApplicationError(Exception):
    """Base application exception."""

    def __init__(self, message: str, error_code: str = "APPLICATION_ERROR", details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}


class DatabaseError(ApplicationError):
    """Database exception wrapper."""

    def __init__(self, message: str = "A database error occurred.", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, error_code="DATABASE_ERROR", details=details)


class AIServiceError(ApplicationError):
    """AI service exception wrapper."""

    def __init__(self, message: str = "An AI service error occurred.", details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, error_code="AI_SERVICE_ERROR", details=details)


def _validation_items(errors: Iterable[dict[str, Any]]) -> list[ValidationErrorItem]:
    return [
        ValidationErrorItem(
            field=".".join(str(part) for part in error.get("loc", [])),
            message=error.get("msg", "Invalid value."),
            error_type=error.get("type", "validation_error"),
        )
        for error in errors
    ]


async def application_exception_handler(_: Request, exc: ApplicationError) -> JSONResponse:
    logger.error("application_exception", extra={"error_code": exc.error_code}, exc_info=exc)
    payload = build_error_response(error_code=exc.error_code, message=exc.message, details=exc.details)
    return JSONResponse(status_code=HTTPStatus.BAD_REQUEST, content=payload.model_dump())


async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    payload = ValidationErrorResponse(errors=_validation_items(exc.errors()))
    return JSONResponse(status_code=HTTPStatus.UNPROCESSABLE_ENTITY, content=payload.model_dump())


async def http_exception_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    payload = build_error_response(error_code="HTTP_ERROR", message=str(exc.detail), details={"status_code": exc.status_code})
    return JSONResponse(status_code=exc.status_code, content=payload.model_dump())


async def sqlalchemy_exception_handler(_: Request, exc: SQLAlchemyError) -> JSONResponse:
    logger.error("database_exception", exc_info=exc)
    payload = build_error_response(error_code="DATABASE_ERROR", message="A database error occurred.")
    return JSONResponse(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, content=payload.model_dump())


async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_exception", exc_info=exc)
    payload = build_error_response(error_code="INTERNAL_SERVER_ERROR", message="An unexpected error occurred.")
    return JSONResponse(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, content=payload.model_dump())


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers."""
    app.add_exception_handler(ApplicationError, application_exception_handler)
    app.add_exception_handler(DatabaseError, sqlalchemy_exception_handler)
    app.add_exception_handler(AIServiceError, application_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
