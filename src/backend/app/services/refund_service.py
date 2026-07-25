from __future__ import annotations

from datetime import UTC, datetime
import json

from openai import OpenAI
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ApplicationError
from app.core.logging import get_logger
from app.models.enums import AIConfidence, EligibilityStatus, RefundStatus, UserRole
from app.repositories.refund_repository import BookingRepository, PassengerRepository, RefundRepository
from app.schemas.refund_feature import (
    AIAnalysisResult,
    BookingPayload,
    PassengerPayload,
    RefundAIAssessment,
    RefundCalculationDetails,
    RefundCreateRequest,
    RefundResponse,
    RefundUpdateRequest,
    RefundValidationResultResponse,
    ValidationIssueResponse,
)
from app.schemas.eligibility import EligibilityRequest as EligibilityCheckRequest
from app.services.base import BaseService
from app.services.eligibility_service import EligibilityService
from app.services.refund_calculation_service import RefundCalculationService

settings = get_settings()
logger = get_logger(__name__)


class ValidationService(BaseService):
    service_name = "validation_service"

    def analyze(self, payload: RefundCreateRequest | RefundUpdateRequest, use_ai: bool = True) -> RefundValidationResultResponse:
        missing_fields: list[str] = []
        validation_issues: list[ValidationIssueResponse] = []

        payment_method = getattr(payload, "payment_method", None)
        if hasattr(payload, "passenger"):
            if not payload.passenger.full_name.strip():
                missing_fields.append("Passenger Name")
            if not payload.passenger.email:
                missing_fields.append("Email")
            if not payload.booking.pnr:
                missing_fields.append("PNR")
            if not payload.booking.ticket_number:
                missing_fields.append("Ticket Number")
        if payment_method is None or not str(payment_method).strip():
            missing_fields.append("Payment Method")

        if hasattr(payload, "booking") and len(payload.booking.pnr.strip()) != 6:
            validation_issues.append(ValidationIssueResponse(field_name="pnr", message="PNR must contain 6 alphanumeric characters.", severity="blocking"))
        if hasattr(payload, "booking") and (not payload.booking.ticket_number.isdigit() or not 10 <= len(payload.booking.ticket_number) <= 14):
            validation_issues.append(ValidationIssueResponse(field_name="ticket_number", message="Ticket number must contain 10 to 14 digits.", severity="blocking"))

        analysis = self._generate_ai_analysis(missing_fields, validation_issues, use_ai)
        return RefundValidationResultResponse(
            missing_fields=analysis.missing_fields,
            validation_issues=validation_issues,
            eligibility_summary=analysis.eligibility_summary,
            case_readiness_summary=analysis.case_readiness_summary,
            ai_mode=analysis.ai_mode,
        )

    def _generate_ai_analysis(self, missing_fields: list[str], validation_issues: list[ValidationIssueResponse], use_ai: bool) -> AIAnalysisResult:
        if use_ai and settings.openai_api_key and settings.openai_api_key != "replace-with-openai-api-key":
            try:
                client = OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)
                prompt = {
                    "missing_fields": missing_fields,
                    "validation_issues": [issue.model_dump() for issue in validation_issues],
                }
                response = client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[
                        {"role": "system", "content": "You summarize refund case readiness and eligibility in concise operational language."},
                        {"role": "user", "content": json.dumps(prompt)},
                    ],
                    temperature=0,
                )
                content = response.choices[0].message.content or "Eligibility requires reviewer confirmation."
                return AIAnalysisResult(
                    missing_fields=missing_fields,
                    eligibility_summary=content,
                    case_readiness_summary=content,
                    ai_mode="openai",
                    raw_response=response.model_dump(),
                )
            except Exception:
                pass

        blocking = any(issue.severity == "blocking" for issue in validation_issues)
        readiness = "Case is not ready for review." if missing_fields or blocking else "Case is ready for review."
        eligibility = (
            "Eligibility cannot be finalized until required fields are complete and validation blockers are cleared."
            if missing_fields or blocking
            else "Eligibility appears suitable for advisory review based on current intake completeness."
        )
        return AIAnalysisResult(
            missing_fields=missing_fields,
            eligibility_summary=eligibility,
            case_readiness_summary=readiness,
            ai_mode="mock",
        )


class RefundService(BaseService):
    service_name = "refund_service"

    def __init__(self, session: Session, validation_service: ValidationService | None = None) -> None:
        self.session = session
        self.passenger_repository = PassengerRepository(session)
        self.booking_repository = BookingRepository(session)
        self.refund_repository = RefundRepository(session)
        self.validation_service = validation_service or ValidationService()
        self.refund_calculation_service = RefundCalculationService()
        self.eligibility_service = EligibilityService(session=session)

    def create_refund(self, payload: RefundCreateRequest) -> RefundResponse:
        if payload.passenger is None:
            payload.passenger = PassengerPayload(
                full_name=payload.passenger_name,
                email=payload.email,
                phone=payload.phone,
            )
        if payload.booking is None:
            payload.booking = BookingPayload(
                pnr=payload.pnr,
                ticket_number=payload.ticket_number,
                route_origin=payload.route_origin,
                route_destination=payload.route_destination,
                cancellation_reason=payload.cancellation_reason,
                original_ticket_fare=payload.original_ticket_fare,
                base_fare=payload.base_fare,
                airport_taxes=payload.airport_taxes,
                fuel_surcharge=payload.fuel_surcharge,
                convenience_fee=payload.convenience_fee,
                seat_selection_fee=payload.seat_selection_fee,
                meal_charges=payload.meal_charges,
                baggage_charges=payload.baggage_charges,
                insurance_fee=payload.insurance_fee,
                processing_fee=payload.processing_fee,
                booking_date=payload.booking_date,
                departure_date=payload.departure_date,
                cancellation_date=payload.cancellation_date,
                currency=payload.currency,
                booking_channel=payload.booking_channel,
                fare_class=payload.fare_class,
                fare_type=payload.fare_type,
                airline=payload.airline,
                ticket_status=payload.ticket_status,
            )
        validation = self.validation_service.analyze(payload)
        passenger = self.passenger_repository.create(payload.passenger.full_name, str(payload.passenger.email), payload.passenger.phone, payload.submitted_by)
        booking_data = payload.booking.model_dump(exclude={"pnr", "ticket_number", "route_origin", "route_destination", "cancellation_reason"})
        booking = self.booking_repository.create_or_update(
            passenger=passenger,
            pnr=payload.booking.pnr,
            ticket_number=payload.booking.ticket_number,
            route_origin=payload.booking.route_origin.upper(),
            route_destination=payload.booking.route_destination.upper(),
            cancellation_reason=payload.booking.cancellation_reason,
            updated_by=payload.submitted_by,
            **booking_data,
        )
        refund = self.refund_repository.create(
            passenger,
            booking,
            payload.payment_method,
            payload.comments,
            payload.submitted_by,
        )

        calculation = self.refund_calculation_service.calculate_refund(booking, refund)
        for key, value in calculation.items():
            setattr(refund, key, value)

        self.refund_repository.add_validation_result(
            refund=refund,
            validation_status="blocking" if validation.validation_issues else "passed",
            blocker_count=len([issue for issue in validation.validation_issues if issue.severity == "blocking"]),
            warning_count=len([issue for issue in validation.validation_issues if issue.severity != "blocking"]),
            validated_at=datetime.now(UTC),
            updated_by=payload.submitted_by,
        )
        refund.status = RefundStatus.SUBMITTED
        refund.readiness_state = EligibilityStatus.INCOMPLETE if validation.missing_fields else EligibilityStatus.READY
        self.refund_repository.add_audit_log(refund, "refund_created", json.dumps(payload.model_dump(), default=str), payload.submitted_by)
        self.refund_repository.commit()
        self.session.refresh(refund)

        try:
            self.eligibility_service.assess(
                EligibilityCheckRequest(refund_request_id=refund.id, top_k=5),
                persist=True,
            )
        except Exception:
            logger.warning("refund_ai_assessment_failed", extra={"refund_id": refund.id})
            refund.ai_summary = "AI assessment unavailable."
            refund.confidence_score = 0
            refund.policy_used = "unavailable"
            self.refund_repository.commit()

        self.session.refresh(refund)
        return self._to_response(refund, validation)

    def list_refunds(self) -> list[RefundResponse]:
        return [self._to_response(refund, None) for refund in self.refund_repository.list_all()]

    def get_refund(self, refund_id: int) -> RefundResponse:
        refund = self.refund_repository.get_by_id(refund_id)
        if refund is None:
            raise ApplicationError(message="Refund request not found.", error_code="REFUND_NOT_FOUND")
        return self._to_response(refund, None)

    def update_refund(self, refund_id: int, payload: RefundUpdateRequest) -> RefundResponse:
        refund = self.refund_repository.get_by_id(refund_id)
        if refund is None:
            raise ApplicationError(message="Refund request not found.", error_code="REFUND_NOT_FOUND")
        refund = self.refund_repository.update(refund, payload.payment_method, payload.comments, UserRole.CUSTOMER_SERVICE_AGENT.value)
        self.refund_repository.add_audit_log(refund, "refund_updated", json.dumps(payload.model_dump(), default=str), UserRole.CUSTOMER_SERVICE_AGENT.value)
        self.refund_repository.commit()
        self.session.refresh(refund)
        return self._to_response(refund, None)

    def validate_refund(self, refund_id: int) -> RefundValidationResultResponse:
        refund = self.refund_repository.get_by_id(refund_id)
        if refund is None:
            raise ApplicationError(message="Refund request not found.", error_code="REFUND_NOT_FOUND")
        payload = RefundCreateRequest(
            passenger={"full_name": refund.passenger.full_name, "email": refund.passenger.email or "unknown@example.com", "phone": refund.passenger.phone},
            booking={
                "pnr": refund.booking.pnr,
                "ticket_number": refund.booking.ticket_number,
                "route_origin": refund.booking.route_origin,
                "route_destination": refund.booking.route_destination,
                "cancellation_reason": refund.booking.cancellation_reason,
                "original_ticket_fare": refund.booking.original_ticket_fare,
                "base_fare": refund.booking.base_fare,
                "airport_taxes": refund.booking.airport_taxes,
                "fuel_surcharge": refund.booking.fuel_surcharge,
                "convenience_fee": refund.booking.convenience_fee,
                "seat_selection_fee": refund.booking.seat_selection_fee,
                "meal_charges": refund.booking.meal_charges,
                "baggage_charges": refund.booking.baggage_charges,
                "insurance_fee": refund.booking.insurance_fee,
                "processing_fee": refund.booking.processing_fee,
                "booking_date": refund.booking.booking_date,
                "departure_date": refund.booking.departure_date,
                "cancellation_date": refund.booking.cancellation_date,
                "currency": refund.booking.currency,
                "booking_channel": refund.booking.booking_channel,
                "fare_class": refund.booking.fare_class,
                "fare_type": refund.booking.fare_type,
                "airline": refund.booking.airline,
                "ticket_status": refund.booking.ticket_status,
            },
            payment_method=refund.payment_method_value or "",
            comments=refund.comments,
            submitted_by=UserRole.CUSTOMER_SERVICE_AGENT.value,
        )
        validation = self.validation_service.analyze(payload)
        self.refund_repository.add_validation_result(
            refund=refund,
            validation_status="blocking" if validation.validation_issues else "passed",
            blocker_count=len([issue for issue in validation.validation_issues if issue.severity == "blocking"]),
            warning_count=len([issue for issue in validation.validation_issues if issue.severity != "blocking"]),
            validated_at=datetime.now(UTC),
            updated_by=UserRole.CUSTOMER_SERVICE_AGENT.value,
        )
        self.refund_repository.commit()

        try:
            self.eligibility_service.assess(
                EligibilityCheckRequest(refund_request_id=refund.id, top_k=5),
                persist=True,
            )
        except Exception:
            logger.warning("refund_ai_assessment_failed", extra={"refund_id": refund.id})

        refund.readiness_state = EligibilityStatus.INCOMPLETE if validation.missing_fields else EligibilityStatus.READY
        self.refund_repository.add_audit_log(refund, "refund_validated", json.dumps(validation.model_dump(), default=str), UserRole.CUSTOMER_SERVICE_AGENT.value)
        self.refund_repository.commit()
        return validation

    def _to_response(self, refund, validation: RefundValidationResultResponse | None) -> RefundResponse:
        latest_validation = validation
        if latest_validation is None and refund.validation_results:
            latest_assessment = refund.eligibility_assessments[-1] if refund.eligibility_assessments else None
            latest_validation = RefundValidationResultResponse(
                missing_fields=[] if refund.payment_method_value else ["Payment Method"],
                validation_issues=[],
                eligibility_summary=latest_assessment.rationale_summary if latest_assessment else "Validation pending.",
                case_readiness_summary="Case is ready for review." if refund.readiness_state == EligibilityStatus.READY else "Case is not ready for review.",
                ai_mode="mock",
            )
        refund_calculation_details = RefundCalculationDetails(
            original_fare=refund.original_fare,
            base_fare=refund.base_fare,
            taxes=refund.taxes,
            fuel_surcharge=refund.booking.fuel_surcharge,
            penalty_amount=refund.penalty_amount,
            processing_fee=refund.processing_fee,
            refundable_amount=refund.refundable_amount,
            non_refundable_amount=refund.non_refundable_amount,
            final_refund=refund.final_refund,
            policy_applied=refund.policy_applied,
            days_before_departure=refund.days_before_departure,
            calculation_timestamp=refund.calculation_timestamp,
            currency=refund.currency,
        )
        ai_assessment = RefundAIAssessment(
            policy_used=refund.policy_used,
            summary=refund.ai_summary,
            confidence=refund.confidence_score,
        )

        return RefundResponse(
            id=refund.id,
            request_id=refund.request_id,
            passenger_name=refund.passenger.full_name,
            email=refund.passenger.email,
            pnr=refund.booking.pnr,
            ticket_number=refund.booking.ticket_number,
            route_origin=refund.booking.route_origin,
            route_destination=refund.booking.route_destination,
            status=refund.status.value if hasattr(refund.status, "value") else str(refund.status),
            readiness_state=refund.readiness_state.value if hasattr(refund.readiness_state, "value") else str(refund.readiness_state),
            payment_method=refund.payment_method_value,
            comments=refund.comments,
            created_at=refund.created_at,
            updated_at=refund.updated_at,
            validation_result=latest_validation,
            refund_calculation=refund_calculation_details,
            ai_assessment=ai_assessment,
        )
