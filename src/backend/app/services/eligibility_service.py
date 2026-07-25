from __future__ import annotations

import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.ai.llm.llm_provider import LLMProvider
from app.ai.llm.ollama_llm_provider import OllamaLLMProvider
from app.core.config import get_settings
from app.core.exceptions import ApplicationError, AIServiceError
from app.core.logging import get_logger
from app.models.enums import AIConfidence, EligibilityStatus
from app.repositories.document_repository import DocumentRepository
from app.repositories.refund_repository import RefundRepository
from app.schemas.eligibility import (
    EligibilityRequest,
    EligibilityResponse,
    PolicyReference,
    ProcessingMetadata,
)
from app.services.retrieval_service import RetrievalService
from app.ai.providers.ollama_embedding_provider import OllamaEmbeddingProvider
from app.ai.vectorstores.chroma_vector_store import ChromaVectorStore
from app.ai.retrievers.query_strategy import SemanticQueryStrategy
from app.ai.retrievers.reranker import SimilarityReranker

logger = get_logger(__name__)

settings = get_settings()

PROMPTS_DIR = settings.prompts_dir / "eligibility"
PROMPT_VERSION = "2.0"
REQUIRED_VARIABLES = [
    "policy_context",
    "documents_context",
    "passenger_name",
    "pnr",
    "ticket_number",
    "route_origin",
    "route_destination",
    "cancellation_reason",
    "fare_class",
    "fare_type",
    "booking_date",
    "departure_date",
    "cancellation_date",
    "days_before_departure",
    "payment_method",
]
FALLBACK_RESPONSE = {
    "eligibility": "manual_review",
    "confidence": 0,
    "reasoning": "AI assessment unavailable. Manual review required.",
    "policy_references": [],
    "missing_information": [],
    "next_action": "Assign for manual review.",
}


class PromptBuilder:
    def __init__(self) -> None:
        self._system_prompt: str | None = None
        self._user_template: str | None = None
        self._repair_prompt: str | None = None

    def _load_system(self) -> str:
        if self._system_prompt is None:
            path = PROMPTS_DIR / "system.md"
            if not path.exists():
                raise ApplicationError(
                    message=f"System prompt not found at {path}",
                    error_code="PROMPT_NOT_FOUND",
                )
            self._system_prompt = path.read_text(encoding="utf-8")
        return self._system_prompt

    def _load_user_template(self) -> str:
        if self._user_template is None:
            path = PROMPTS_DIR / "user.md"
            if not path.exists():
                raise ApplicationError(
                    message=f"User prompt template not found at {path}",
                    error_code="PROMPT_NOT_FOUND",
                )
            self._user_template = path.read_text(encoding="utf-8")
        return self._user_template

    def load_repair_prompt(self) -> str:
        if self._repair_prompt is None:
            path = PROMPTS_DIR / "json_repair.txt"
            if path.exists():
                self._repair_prompt = path.read_text(encoding="utf-8")
            else:
                self._repair_prompt = (
                    "Return ONLY valid JSON matching the expected schema. "
                    "No markdown, no explanation. Correct the JSON syntax."
                )
        return self._repair_prompt

    def build(
        self,
        refund,
        chunks_text: str,
        documents_text: str,
    ) -> tuple[str, str]:
        system = self._load_system()
        template = self._load_user_template()

        booking = refund.booking
        passenger = refund.passenger

        variables = {
            "policy_context": chunks_text,
            "documents_context": documents_text,
            "passenger_name": passenger.full_name,
            "pnr": booking.pnr,
            "ticket_number": booking.ticket_number,
            "route_origin": booking.route_origin,
            "route_destination": booking.route_destination,
            "cancellation_reason": booking.cancellation_reason,
            "fare_class": booking.fare_class,
            "fare_type": booking.fare_type,
            "booking_date": str(booking.booking_date),
            "departure_date": str(booking.departure_date),
            "cancellation_date": str(booking.cancellation_date),
            "days_before_departure": str(refund.days_before_departure or "N/A"),
            "payment_method": refund.payment_method_value or "N/A",
        }

        missing_vars = [v for v in REQUIRED_VARIABLES if v not in variables]
        if missing_vars:
            raise ApplicationError(
                message=f"Missing required prompt variables: {missing_vars}",
                error_code="PROMPT_VARIABLES_MISSING",
            )

        user_prompt = template
        for key, value in variables.items():
            user_prompt = user_prompt.replace("{{" + key + "}}", str(value))

        unresolved = re.findall(r"\{\{(\w+)\}\}", user_prompt)
        if unresolved:
            logger.warning(
                "unresolved_prompt_variables",
                extra={"variables": unresolved},
            )

        return system, user_prompt


class ResponseValidator:
    MINIMAL_FIELDS = {"eligibility", "confidence", "reasoning", "policy_references", "missing_information", "next_action"}

    def _clean_json(self, raw: str) -> str:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:].strip()
        return cleaned

    def _parse_policy_references(self, refs: list) -> list[PolicyReference]:
        parsed: list[PolicyReference] = []
        for ref in refs:
            if not isinstance(ref, dict):
                continue
            parsed.append(
                PolicyReference(
                    policy_code=ref.get("policy_code", "UNKNOWN"),
                    policy_title=ref.get("policy_title", ""),
                    section=ref.get("section", ""),
                    rule_summary=ref.get("rule_summary", ""),
                    chunk_id=ref.get("chunk_id"),
                    similarity_score=ref.get("similarity_score"),
                    page=ref.get("page"),
                    version=ref.get("version"),
                )
            )
        return parsed

    def validate(self, raw: str) -> EligibilityResponse:
        cleaned = self._clean_json(raw)

        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise AIServiceError(
                message=f"Failed to parse LLM response as JSON: {exc}",
            )

        missing = self.MINIMAL_FIELDS - set(parsed.keys())
        if missing:
            logger.warning(
                "llm_response_missing_fields",
                extra={"missing_fields": list(missing)},
            )

        reasoning_steps = parsed.get("reasoning_steps", [])
        if isinstance(reasoning_steps, list):
            reasonings = [str(s) for s in reasoning_steps]
        else:
            reasonings = []

        try:
            return EligibilityResponse(
                eligibility=parsed.get("eligibility", "manual_review"),
                confidence=max(0, min(int(parsed.get("confidence", 0)), 100)),
                reasoning=parsed.get("reasoning", "No reasoning provided."),
                reasonings=reasonings,
                policy_references=self._parse_policy_references(parsed.get("policy_references", [])),
                missing_information=parsed.get("missing_information", []),
                next_action=parsed.get("next_action", "Assign for manual review."),
                ai_mode="llm",
            )
        except (ValidationError, TypeError, ValueError) as exc:
            raise AIServiceError(
                message=f"LLM response validation failed: {exc}",
            )


class EligibilityService:
    def __init__(
        self,
        session: Session,
        llm_provider: LLMProvider | None = None,
        retrieval_service: RetrievalService | None = None,
    ) -> None:
        self._session = session
        self._llm_provider = llm_provider or OllamaLLMProvider()
        self._refund_repo = RefundRepository(session)
        self._document_repo = DocumentRepository(session)
        self._prompt_builder = PromptBuilder()
        self._response_validator = ResponseValidator()

        self._retrieval_service = retrieval_service or RetrievalService(
            session=session,
            embedding_provider=OllamaEmbeddingProvider(),
            vector_store=ChromaVectorStore(),
            query_strategy=SemanticQueryStrategy(),
            reranker=SimilarityReranker(),
        )

    def assess(self, payload: EligibilityRequest, persist: bool = False) -> EligibilityResponse:
        refund_request_id = payload.refund_request_id
        top_k = payload.top_k
        start_time = time.time()

        refund = self._refund_repo.get_by_id(refund_request_id)
        if refund is None:
            raise ApplicationError(
                message="Refund request not found.",
                error_code="REFUND_NOT_FOUND",
            )

        logger.info(
            "eligibility_assessment_started",
            extra={"refund_request_id": refund_request_id},
        )

        search_result = self._retrieval_service.search(
            refund_request_id=refund_request_id,
            top_k=top_k,
        )

        chunks_text = self._format_chunks(search_result.results)
        documents_text = self._format_documents(refund_request_id)

        system_prompt, user_prompt = self._prompt_builder.build(
            refund, chunks_text, documents_text,
        )

        try:
            raw_response = self._llm_provider.generate(
                prompt=user_prompt,
                system=system_prompt,
            )
            logger.debug(
                "llm_raw_response",
                extra={"refund_request_id": refund_request_id, "response_length": len(raw_response)},
            )
            result = self._response_validator.validate(raw_response)
        except AIServiceError:
            logger.warning(
                "llm_attempt_failed_retrying",
                extra={"refund_request_id": refund_request_id},
            )
            try:
                repair_prompt = self._prompt_builder.load_repair_prompt()
                raw_response = self._llm_provider.generate(
                    prompt=repair_prompt,
                    system=system_prompt,
                )
                result = self._response_validator.validate(raw_response)
            except AIServiceError:
                logger.error(
                    "llm_assessment_failed",
                    extra={"refund_request_id": refund_request_id},
                )
                result = self._fallback()

        elapsed = (time.time() - start_time) * 1000

        llm_model = "unknown"
        if hasattr(self._llm_provider, "_model"):
            llm_model = self._llm_provider._model

        result.processing_metadata = ProcessingMetadata(
            model=llm_model,
            embedding_model=settings.ollama_embedding_model,
            prompt_version=PROMPT_VERSION,
            retrieval_top_k=top_k,
            retrieved_chunks=len(search_result.results),
            processing_time_ms=round(elapsed, 2),
        )

        if persist:
            self._persist_assessment(refund, result)

        return result

    def _persist_assessment(self, refund, result: EligibilityResponse) -> None:
        self._refund_repo.add_eligibility_assessment(
            refund=refund,
            assessment_outcome=self._map_eligibility(result.eligibility),
            rationale_summary=result.reasoning,
            confidence_level=self._map_confidence(result.confidence),
            assessed_at=datetime.now(UTC),
            updated_by="system",
        )
        self._refund_repo.add_ai_summary(
            refund=refund,
            summary_text=result.reasoning,
            generated_at=datetime.now(UTC),
            updated_by="system",
        )
        refund.ai_summary = result.reasoning
        refund.confidence_score = result.confidence
        refund.policy_used = (
            result.processing_metadata.model
            if result.processing_metadata
            else "unknown"
        )
        self._refund_repo.commit()

    @staticmethod
    def _map_eligibility(value: str) -> EligibilityStatus:
        mapping = {
            "eligible": EligibilityStatus.ADVISORY_ELIGIBLE,
            "ineligible": EligibilityStatus.ADVISORY_INELIGIBLE,
            "manual_review": EligibilityStatus.MANUAL_REVIEW_REQUIRED,
        }
        return mapping.get(value, EligibilityStatus.MANUAL_REVIEW_REQUIRED)

    @staticmethod
    def _map_confidence(value: int) -> AIConfidence:
        if value >= 70:
            return AIConfidence.HIGH
        if value >= 40:
            return AIConfidence.MEDIUM
        return AIConfidence.LOW

    def _format_chunks(self, results: list) -> str:
        parts: list[str] = []
        for i, r in enumerate(results, start=1):
            parts.append(
                f"[{i}] Policy: {r.policy_code} ({r.policy_title} v{r.policy_version}) [Chunk ID: {r.chunk_id}]\n"
                f"    Section: {r.section_title or 'N/A'}\n"
                f"    Page: {r.page_number or 'N/A'}\n"
                f"    Relevance: {r.similarity_score:.2%}\n"
                f"    Text: {r.chunk_text[:500]}"
            )
        return "\n\n".join(parts) if parts else "No policy chunks retrieved."

    def _format_documents(self, refund_request_id: int) -> str:
        docs = self._document_repo.list_by_refund(refund_request_id)
        if not docs:
            return "No documents uploaded."
        lines: list[str] = []
        for d in docs:
            lines.append(f"- {d.original_filename} ({d.document_type.value}, {d.upload_status.value})")
        return "\n".join(lines)

    def _fallback(self) -> EligibilityResponse:
        return EligibilityResponse(
            eligibility=FALLBACK_RESPONSE["eligibility"],
            confidence=FALLBACK_RESPONSE["confidence"],
            reasoning=FALLBACK_RESPONSE["reasoning"],
            policy_references=[],
            missing_information=FALLBACK_RESPONSE["missing_information"],
            next_action=FALLBACK_RESPONSE["next_action"],
            ai_mode="fallback",
        )
