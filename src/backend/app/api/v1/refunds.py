from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.schemas.refund_feature import RefundCreateRequest, RefundUpdateRequest, RefundValidationApiResponse, RefundValidationRequest
from app.services.refund_service import RefundService

router = APIRouter(prefix="/refunds", tags=["Refunds"])


def get_refund_service(session: Session = Depends(get_database_session)) -> RefundService:
    return RefundService(session=session)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_refund(payload: RefundCreateRequest, service: RefundService = Depends(get_refund_service)):
    refund = service.create_refund(payload)
    return build_success_response(data=refund.model_dump(), message="Refund created successfully.")


@router.get("")
def list_refunds(service: RefundService = Depends(get_refund_service)):
    refunds = service.list_refunds()
    return build_success_response(data={"items": [item.model_dump() for item in refunds], "total": len(refunds)}, message="Refunds retrieved successfully.")


@router.get("/{refund_id}")
def get_refund(refund_id: int, service: RefundService = Depends(get_refund_service)):
    refund = service.get_refund(refund_id)
    return build_success_response(data=refund.model_dump(), message="Refund retrieved successfully.")


@router.put("/{refund_id}")
def update_refund(refund_id: int, payload: RefundUpdateRequest, service: RefundService = Depends(get_refund_service)):
    refund = service.update_refund(refund_id, payload)
    return build_success_response(data=refund.model_dump(), message="Refund updated successfully.")


@router.post("/{refund_id}/validate")
def validate_refund(refund_id: int, _: RefundValidationRequest, service: RefundService = Depends(get_refund_service)):
    validation = service.validate_refund(refund_id)
    refund = service.get_refund(refund_id)
    result = RefundValidationApiResponse(refund=refund, validation=validation)
    return build_success_response(data=result.model_dump(), message="Refund validated successfully.")
