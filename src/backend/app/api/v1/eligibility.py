from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.llm.ollama_llm_provider import OllamaLLMProvider
from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.schemas.eligibility import EligibilityRequest
from app.services.eligibility_service import EligibilityService

router = APIRouter(prefix="/eligibility", tags=["Eligibility"])


def _build_service(session: Session) -> EligibilityService:
    return EligibilityService(
        session=session,
        llm_provider=OllamaLLMProvider(),
    )


@router.post("/assess")
def assess_eligibility(
    payload: EligibilityRequest,
    session: Session = Depends(get_database_session),
):
    service = _build_service(session)
    result = service.assess(payload)
    return build_success_response(
        data=result.model_dump(),
        message="Eligibility assessment completed.",
    )
