from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ApplicationError, AIServiceError
from app.models.enums import AIConfidence, EligibilityStatus
from app.schemas.eligibility import EligibilityRequest
from app.services.eligibility_service import EligibilityService


class TestEligibilityService:
    def test_assess_success(self, db_session: Session, mock_llm_provider: MagicMock, seeded_refund):
        service = EligibilityService(session=db_session, llm_provider=mock_llm_provider)

        mock_retrieval = MagicMock()
        from app.schemas.retrieval import SearchChunkResult, SearchResponse
        mock_retrieval.search.return_value = SearchResponse(
            query="test", refund_request_id=seeded_refund.id, top_k=5,
            results=[], total_results=0,
        )
        service._retrieval_service = mock_retrieval

        payload = EligibilityRequest(refund_request_id=seeded_refund.id, top_k=5)
        result = service.assess(payload)

        assert result.eligibility == "eligible"
        assert result.confidence == 85
        assert result.ai_mode == "llm"
        assert result.processing_metadata is not None
        assert result.processing_metadata.model == "test-model"

    def test_assess_refund_not_found(self, db_session: Session, mock_llm_provider: MagicMock):
        service = EligibilityService(session=db_session, llm_provider=mock_llm_provider)
        payload = EligibilityRequest(refund_request_id=999, top_k=5)

        with pytest.raises(ApplicationError):
            service.assess(payload)

    def test_assess_llm_failure_fallback(self, db_session: Session, seeded_refund):
        failing_llm = MagicMock()
        failing_llm.generate.side_effect = AIServiceError(message="LLM down")
        failing_llm._model = "test-model"

        service = EligibilityService(session=db_session, llm_provider=failing_llm)

        mock_retrieval = MagicMock()
        from app.schemas.retrieval import SearchResponse
        mock_retrieval.search.return_value = SearchResponse(
            query="test", refund_request_id=seeded_refund.id, top_k=5,
            results=[], total_results=0,
        )
        service._retrieval_service = mock_retrieval

        payload = EligibilityRequest(refund_request_id=seeded_refund.id, top_k=5)
        result = service.assess(payload)

        assert result.eligibility == "manual_review"
        assert result.confidence == 0
        assert result.ai_mode == "fallback"
        assert "AI assessment unavailable" in result.reasoning

    def test_assess_with_persist(self, db_session: Session, mock_llm_provider: MagicMock, seeded_refund):
        service = EligibilityService(session=db_session, llm_provider=mock_llm_provider)

        mock_retrieval = MagicMock()
        from app.schemas.retrieval import SearchResponse
        mock_retrieval.search.return_value = SearchResponse(
            query="test", refund_request_id=seeded_refund.id, top_k=5,
            results=[], total_results=0,
        )
        service._retrieval_service = mock_retrieval

        payload = EligibilityRequest(refund_request_id=seeded_refund.id, top_k=5)
        result = service.assess(payload, persist=True)

        assert result.ai_mode == "llm"
        db_session.refresh(seeded_refund)
        assert seeded_refund.ai_summary == "Test reasoning."
        assert seeded_refund.confidence_score == 85

    def test_format_chunks_empty(self):
        service = EligibilityService.__new__(EligibilityService)
        result = service._format_chunks([])
        assert result == "No policy chunks retrieved."

    def test_format_documents_empty(self, db_session: Session):
        service = EligibilityService(session=db_session, llm_provider=MagicMock())
        result = service._format_documents(999)
        assert result == "No documents uploaded."

    def test_map_eligibility(self):
        assert EligibilityService._map_eligibility("eligible") == EligibilityStatus.ADVISORY_ELIGIBLE
        assert EligibilityService._map_eligibility("ineligible") == EligibilityStatus.ADVISORY_INELIGIBLE
        assert EligibilityService._map_eligibility("manual_review") == EligibilityStatus.MANUAL_REVIEW_REQUIRED
        assert EligibilityService._map_eligibility("unknown") == EligibilityStatus.MANUAL_REVIEW_REQUIRED

    def test_map_confidence(self):
        assert EligibilityService._map_confidence(85) == AIConfidence.HIGH
        assert EligibilityService._map_confidence(55) == AIConfidence.MEDIUM
        assert EligibilityService._map_confidence(20) == AIConfidence.LOW
        assert EligibilityService._map_confidence(70) == AIConfidence.HIGH
        assert EligibilityService._map_confidence(40) == AIConfidence.MEDIUM
