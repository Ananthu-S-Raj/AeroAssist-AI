from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SearchChunkResult(BaseModel):
    chunk_id: int
    chunk_index: int
    page_number: int | None = None
    section_title: str | None = None
    chunk_text: str
    similarity_score: float
    policy_id: int
    policy_code: str
    policy_title: str
    policy_version: str
    policy_category: str


class SearchResponse(BaseModel):
    query: str
    refund_request_id: int
    top_k: int
    results: list[SearchChunkResult]
    total_results: int


class SearchRequest(BaseModel):
    refund_request_id: int = Field(..., description="ID of the refund request to generate search from")
    top_k: int = Field(default=5, ge=1, le=50, description="Number of results to return")
