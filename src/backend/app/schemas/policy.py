from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import PolicyCategory, PolicyStatus


class PolicyUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    policy_code: str
    title: str
    category: PolicyCategory
    version: str
    description: str | None = None
    effective_date: datetime
    uploaded_at: datetime
    uploaded_by: str
    original_filename: str
    stored_filename: str
    mime_type: str
    file_size: int
    sha256_hash: str
    status: PolicyStatus
    notes: str | None = None


class PolicyMetadata(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    policy_code: str
    title: str
    category: PolicyCategory
    version: str
    description: str | None = None
    effective_date: datetime
    uploaded_at: datetime
    uploaded_by: str
    original_filename: str
    stored_filename: str
    storage_path: str
    mime_type: str
    file_size: int
    sha256_hash: str
    status: PolicyStatus
    notes: str | None = None
    knowledge_base_status: str | None = None
    chunk_count: int | None = None
    embedding_status: str | None = None
    last_indexed_at: datetime | None = None


class PolicyListResponse(BaseModel):
    items: list[PolicyMetadata]
    total: int


class PolicyUpdateRequest(BaseModel):
    title: str | None = Field(None, max_length=255)
    description: str | None = None
    category: PolicyCategory | None = None
    notes: str | None = None
