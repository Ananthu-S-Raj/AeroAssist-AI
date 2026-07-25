from fastapi import APIRouter, status

from app.core.response import build_success_response
from app.schemas.code_review import CodeReviewRequest
from app.services.code_review_service import CodeReviewService

router = APIRouter(prefix="/code-review", tags=["Code Review"])
service = CodeReviewService()


@router.post("", status_code=status.HTTP_200_OK)
def review_code(payload: CodeReviewRequest):
    report = service.review_folder(payload.folder_path)
    return build_success_response(data=report.model_dump(), message="Code review completed successfully.")
