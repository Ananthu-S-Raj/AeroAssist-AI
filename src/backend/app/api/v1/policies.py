from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.models.enums import PolicyCategory
from app.schemas.policy import PolicyListResponse, PolicyMetadata, PolicyUpdateRequest, PolicyUploadResponse
from app.services.policy_service import PolicyService

router = APIRouter(prefix="/policies", tags=["Policies"])


def get_policy_service(session: Session = Depends(get_database_session)) -> PolicyService:
    return PolicyService(session=session)


@router.post("", status_code=status.HTTP_201_CREATED)
def upload_policy(
    policy_code: str = Form(...),
    title: str = Form(...),
    category: PolicyCategory = Form(...),
    version: str = Form(...),
    effective_date: datetime = Form(...),
    file: UploadFile = File(...),
    uploaded_by: str = Form(...),
    description: str | None = Form(None),
    notes: str | None = Form(None),
    service: PolicyService = Depends(get_policy_service),
):
    settings = get_settings()
    max_bytes = settings.policy_max_upload_mb * 1024 * 1024
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.policy_max_upload_mb} MB limit.",
        )
    file_bytes = file.file.read()
    result = service.upload(
        policy_code=policy_code,
        title=title,
        category=category,
        version=version,
        effective_date=effective_date,
        file_bytes=file_bytes,
        original_filename=file.filename or "unknown",
        mime_type=file.content_type or "application/pdf",
        uploaded_by=uploaded_by,
        description=description,
        notes=notes,
    )
    return build_success_response(data=result.model_dump(), message="Policy uploaded successfully.")


@router.get("")
def list_policies(
    service: PolicyService = Depends(get_policy_service),
):
    items = service.list_all()
    result = PolicyListResponse(items=items, total=len(items))
    return build_success_response(data=result.model_dump(), message="Policies retrieved successfully.")


@router.get("/{policy_id}")
def get_policy_metadata(
    policy_id: int,
    service: PolicyService = Depends(get_policy_service),
):
    metadata = service.get_metadata(policy_id)
    return build_success_response(data=metadata.model_dump(), message="Policy metadata retrieved successfully.")


@router.put("/{policy_id}")
def update_policy_metadata(
    policy_id: int,
    payload: PolicyUpdateRequest,
    service: PolicyService = Depends(get_policy_service),
):
    metadata = service.update_metadata(
        policy_id,
        title=payload.title,
        description=payload.description,
        category=payload.category.value if payload.category else None,
        notes=payload.notes,
    )
    return build_success_response(data=metadata.model_dump(), message="Policy metadata updated successfully.")


@router.delete("/{policy_id}", status_code=status.HTTP_200_OK)
def delete_policy(
    policy_id: int,
    service: PolicyService = Depends(get_policy_service),
):
    service.delete(policy_id)
    return build_success_response(message="Policy deleted successfully.")


@router.patch("/{policy_id}/activate")
def activate_policy(
    policy_id: int,
    service: PolicyService = Depends(get_policy_service),
):
    metadata = service.activate(policy_id)
    return build_success_response(data=metadata.model_dump(), message="Policy activated successfully.")


@router.patch("/{policy_id}/archive")
def archive_policy(
    policy_id: int,
    service: PolicyService = Depends(get_policy_service),
):
    metadata = service.archive(policy_id)
    return build_success_response(data=metadata.model_dump(), message="Policy archived successfully.")
