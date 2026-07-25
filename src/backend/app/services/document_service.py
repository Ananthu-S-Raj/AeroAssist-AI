from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ApplicationError
from app.models.domain import Document, RefundRequest
from app.models.enums import DocumentType, UploadStatus, ValidationStatus
from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentMetadata, DocumentUploadResponse
from app.services.base import BaseService

settings = get_settings()

_ALLOWED_MIME_TYPES: set[str] = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/tiff",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class DocumentService(BaseService):
    service_name = "document_service"

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = DocumentRepository(session)

    def upload(
        self,
        refund_request_id: int,
        document_type: DocumentType,
        file_bytes: bytes,
        original_filename: str,
        mime_type: str,
        uploaded_by: str,
        notes: str | None = None,
    ) -> DocumentUploadResponse:
        if mime_type not in _ALLOWED_MIME_TYPES:
            raise ApplicationError(
                message=f"Unsupported file type: {mime_type}",
                error_code="UNSUPPORTED_FILE_TYPE",
            )

        refund = self.session.get(RefundRequest, refund_request_id)
        if refund is None:
            raise ApplicationError(
                message="Refund request not found.",
                error_code="REFUND_NOT_FOUND",
            )

        sha256_hash = hashlib.sha256(file_bytes).hexdigest()
        ext = Path(original_filename).suffix or ""
        stored_filename = f"{uuid.uuid4().hex}{ext}"

        request_dir = settings.uploads_dir / "refunds" / refund.request_id
        request_dir.mkdir(parents=True, exist_ok=True)
        storage_path = request_dir / stored_filename
        storage_path.write_bytes(file_bytes)

        now = datetime.now(timezone.utc)
        document = Document(
            refund_request_id=refund_request_id,
            document_type=document_type,
            original_filename=original_filename,
            stored_filename=stored_filename,
            storage_path=str(storage_path),
            mime_type=mime_type,
            file_size=len(file_bytes),
            sha256_hash=sha256_hash,
            upload_status=UploadStatus.UPLOADED,
            validation_status=ValidationStatus.PENDING,
            uploaded_at=now,
            uploaded_by=uploaded_by,
            notes=notes,
            created_by=uploaded_by,
            updated_by=uploaded_by,
        )
        self.repository.create(document)
        self.session.commit()
        self.session.refresh(document)

        return DocumentUploadResponse.model_validate(document)

    def list_by_refund(self, refund_request_id: int) -> list[DocumentMetadata]:
        documents = self.repository.list_by_refund(refund_request_id)
        return [DocumentMetadata.model_validate(doc) for doc in documents]

    def get_metadata(self, document_id: int, refund_request_id: int) -> DocumentMetadata:
        document = self.repository.get_by_refund_and_id(document_id, refund_request_id)
        if document is None:
            raise ApplicationError(
                message="Document not found.",
                error_code="DOCUMENT_NOT_FOUND",
            )
        return DocumentMetadata.model_validate(document)

    def delete(self, document_id: int, refund_request_id: int) -> None:
        document = self.repository.get_by_refund_and_id(document_id, refund_request_id)
        if document is None:
            raise ApplicationError(
                message="Document not found.",
                error_code="DOCUMENT_NOT_FOUND",
            )

        storage_path = Path(document.storage_path)
        if storage_path.exists():
            storage_path.unlink()

        self.repository.delete(document)
        self.session.commit()
