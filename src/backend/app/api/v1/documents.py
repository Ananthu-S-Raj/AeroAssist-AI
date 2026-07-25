from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.models.enums import DocumentType
from app.schemas.document import DocumentListResponse, DocumentMetadata, DocumentUploadResponse
from app.services.document_service import DocumentService

router = APIRouter(prefix="/refunds/{refund_id}/documents", tags=["Documents"])


def get_document_service(session: Session = Depends(get_database_session)) -> DocumentService:
    return DocumentService(session=session)


@router.post("", status_code=status.HTTP_201_CREATED)
def upload_document(
    refund_id: int,
    file: UploadFile = File(...),
    document_type: DocumentType = Form(...),
    uploaded_by: str = Form(...),
    notes: str | None = Form(None),
    service: DocumentService = Depends(get_document_service),
):
    settings = get_settings()
    max_bytes = settings.document_max_upload_mb * 1024 * 1024
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.document_max_upload_mb} MB limit.",
        )
    file_bytes = file.file.read()
    result = service.upload(
        refund_request_id=refund_id,
        document_type=document_type,
        file_bytes=file_bytes,
        original_filename=file.filename or "unknown",
        mime_type=file.content_type or "application/octet-stream",
        uploaded_by=uploaded_by,
        notes=notes,
    )
    return build_success_response(data=result.model_dump(), message="Document uploaded successfully.")


@router.get("")
def list_documents(
    refund_id: int,
    service: DocumentService = Depends(get_document_service),
):
    items = service.list_by_refund(refund_id)
    result = DocumentListResponse(items=items, total=len(items))
    return build_success_response(data=result.model_dump(), message="Documents retrieved successfully.")


@router.get("/{document_id}")
def get_document_metadata(
    refund_id: int,
    document_id: int,
    service: DocumentService = Depends(get_document_service),
):
    metadata = service.get_metadata(document_id, refund_id)
    return build_success_response(data=metadata.model_dump(), message="Document metadata retrieved successfully.")


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
def delete_document(
    refund_id: int,
    document_id: int,
    service: DocumentService = Depends(get_document_service),
):
    service.delete(document_id, refund_id)
    return build_success_response(message="Document deleted successfully.")
