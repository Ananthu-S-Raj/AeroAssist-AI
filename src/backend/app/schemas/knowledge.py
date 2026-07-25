from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import PolicyCategory, PolicyStatus


class PolicyChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    policy_document_id: int
    chunk_index: int
    page_number: int | None = None
    section_title: str | None = None
    chunk_text: str
    character_count: int
    token_estimate: int
    chunk_hash: str
    created_at: datetime


class PolicyChunkListResponse(BaseModel):
    items: list[PolicyChunkResponse]
    total: int
