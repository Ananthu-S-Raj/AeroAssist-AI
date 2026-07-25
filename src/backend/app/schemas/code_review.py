from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class CodeReviewRequest(BaseModel):
    folder_path: str = Field(min_length=1, max_length=400)


class ReviewFinding(BaseModel):
    file_path: str
    category: Literal[
        "naming",
        "maintainability",
        "readability",
        "exception_handling",
        "security",
        "configuration",
        "duplication",
        "complexity",
        "documentation",
    ]
    severity: Literal["low", "medium", "high", "critical"]
    summary: str
    recommendation: str
    line_hint: int | None = None


class FileReviewSummary(BaseModel):
    file_path: str
    language: str
    quality_score: int = Field(ge=0, le=100)
    severity: Literal["low", "medium", "high", "critical"]
    findings_count: int


class CodeReviewResponse(BaseModel):
    folder_path: str
    scanned_file_count: int
    scanned_languages: list[str]
    quality_score: int = Field(ge=0, le=100)
    severity: Literal["low", "medium", "high", "critical"]
    overall_readiness: str
    findings: list[ReviewFinding]
    recommendations: list[str]
    file_summaries: list[FileReviewSummary]
    ai_mode: Literal["mock", "llm"]
