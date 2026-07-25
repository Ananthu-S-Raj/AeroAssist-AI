from typing import Any

from pydantic import BaseModel, Field


class CommonResponse(BaseModel):
    """Common API response structure."""

    success: bool = True
    message: str = Field(default="Request completed successfully.")
    data: dict[str, Any] | None = None


class HealthResponse(BaseModel):
    """Health response schema."""

    status: str
    application: str
    version: str
    database: str


class ErrorResponse(BaseModel):
    """Error response schema."""

    success: bool = False
    error_code: str
    message: str
    details: dict[str, Any] | None = None


class MessageResponse(BaseModel):
    """Simple message response schema."""

    success: bool = True
    message: str
