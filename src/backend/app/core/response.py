from math import ceil
from typing import Any, Generic, Sequence, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationMeta(BaseModel):
    """Pagination metadata for paginated responses."""

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1)
    total_items: int = Field(default=0, ge=0)
    total_pages: int = Field(default=0, ge=0)


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response wrapper."""

    success: bool = True
    message: str = "Request completed successfully."
    data: T | None = None


class ErrorResponse(BaseModel):
    """Standard error response wrapper."""

    success: bool = False
    error_code: str
    message: str
    details: dict[str, Any] | None = None


class ValidationErrorItem(BaseModel):
    """Validation error item representation."""

    field: str
    message: str
    error_type: str


class ValidationErrorResponse(BaseModel):
    """Standard validation error response wrapper."""

    success: bool = False
    error_code: str = "VALIDATION_ERROR"
    message: str = "Validation failed."
    errors: list[ValidationErrorItem] = Field(default_factory=list)


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""

    success: bool = True
    message: str = "Request completed successfully."
    data: Sequence[T] = Field(default_factory=list)
    pagination: PaginationMeta


def build_success_response(data: T | None = None, message: str = "Request completed successfully.") -> SuccessResponse[T]:
    """Build a standard success response."""
    return SuccessResponse[T](data=data, message=message)


def build_error_response(error_code: str, message: str, details: dict[str, Any] | None = None) -> ErrorResponse:
    """Build a standard error response."""
    return ErrorResponse(error_code=error_code, message=message, details=details)


def build_paginated_response(items: Sequence[T], total_items: int, page: int, page_size: int, message: str = "Request completed successfully.") -> PaginatedResponse[T]:
    """Build a paginated response wrapper."""
    total_pages = ceil(total_items / page_size) if page_size else 0
    pagination = PaginationMeta(page=page, page_size=page_size, total_items=total_items, total_pages=total_pages)
    return PaginatedResponse[T](data=items, pagination=pagination, message=message)
