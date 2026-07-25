from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DocumentType, UploadStatus, ValidationStatus


class DocumentUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    refund_request_id: int
    document_type: DocumentType
    original_filename: str
    stored_filename: str
    mime_type: str
    file_size: int
    sha256_hash: str
    upload_status: UploadStatus
    validation_status: ValidationStatus
    uploaded_at: datetime
    uploaded_by: str
    notes: str | None = None


class DocumentMetadata(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    refund_request_id: int
    document_type: DocumentType
    original_filename: str
    stored_filename: str
    storage_path: str
    mime_type: str
    file_size: int
    sha256_hash: str
    upload_status: UploadStatus
    validation_status: ValidationStatus
    uploaded_at: datetime
    uploaded_by: str
    notes: str | None = None


class DocumentListResponse(BaseModel):
    items: list[DocumentMetadata]
    total: int
