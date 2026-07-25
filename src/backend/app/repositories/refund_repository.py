from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.models.domain import AISummary, AuditLog, Booking, EligibilityAssessment, Passenger, RefundRequest, ValidationResult
from app.models.enums import EligibilityStatus, RefundStatus, UserRole
from app.repositories.base import BaseRepository


def _audit_fields(actor: str) -> dict[str, str]:
    return {
        "created_by": actor,
        "updated_by": actor,
        "actor_role": UserRole.CUSTOMER_SERVICE_AGENT.value,
    }


class PassengerRepository(BaseRepository[Passenger]):
    def get_by_email(self, email: str) -> Passenger | None:
        statement = select(Passenger).where(Passenger.email == email, Passenger.is_deleted.is_(False))
        return self.session.scalar(statement)

    def create(self, full_name: str, email: str, phone: str | None, created_by: str) -> Passenger:
        existing = self.get_by_email(email)
        if existing is not None:
            existing.full_name = full_name
            existing.phone = phone
            existing.updated_by = created_by
            return existing
        normalized_local_part = email.split("@")[0].replace(".", "").replace("+", "").replace("-", "")
        unique_code = f"PAX-{normalized_local_part[:6].upper()}-{abs(hash(email)) % 10000:04d}"
        passenger = Passenger(
            passenger_code=unique_code,
            full_name=full_name,
            email=email,
            phone=phone,
            **_audit_fields(created_by),
        )
        return self.add(passenger)


class BookingRepository(BaseRepository[Booking]):
    def get_by_pnr(self, pnr: str) -> Booking | None:
        statement = select(Booking).where(Booking.pnr == pnr, Booking.is_deleted.is_(False))
        return self.session.scalar(statement)

    def create_or_update(self, passenger: Passenger, pnr: str, ticket_number: str, route_origin: str, route_destination: str, cancellation_reason: str, updated_by: str, **kwargs) -> Booking:
        booking = self.get_by_pnr(pnr)
        if booking is None:
            booking = Booking(
                passenger=passenger,
                pnr=pnr,
                ticket_number=ticket_number,
                route_origin=route_origin,
                route_destination=route_destination,
                cancellation_reason=cancellation_reason,
                **_audit_fields(updated_by),
                **kwargs
            )
            return self.add(booking)
        booking.ticket_number = ticket_number
        booking.route_origin = route_origin
        booking.route_destination = route_destination
        booking.cancellation_reason = cancellation_reason
        booking.updated_by = updated_by
        for key, value in kwargs.items():
            setattr(booking, key, value)
        return booking


_DEFAULT_LOADS = (
    joinedload(RefundRequest.passenger),
    joinedload(RefundRequest.booking),
    joinedload(RefundRequest.validation_results),
    joinedload(RefundRequest.eligibility_assessments),
)

class RefundRepository(BaseRepository[RefundRequest]):
    def list_all(self) -> list[RefundRequest]:
        statement = (
            select(RefundRequest)
            .options(*_DEFAULT_LOADS)
            .where(RefundRequest.is_deleted.is_(False))
            .order_by(RefundRequest.id.desc())
        )
        return list(self.session.scalars(statement).unique().all())

    def get_by_id(self, refund_id: int) -> RefundRequest | None:
        statement = (
            select(RefundRequest)
            .options(*_DEFAULT_LOADS)
            .where(RefundRequest.id == refund_id, RefundRequest.is_deleted.is_(False))
        )
        return self.session.scalar(statement)

    def create(self, passenger: Passenger, booking: Booking, payment_method: str, comments: str | None, created_by: str) -> RefundRequest:
        existing_count = self.session.query(RefundRequest).count()
        unique_request_id = f"REQ-{booking.pnr}-{booking.ticket_number[-4:]}-{existing_count + 1:04d}"
        refund = RefundRequest(
            request_id=unique_request_id,
            passenger=passenger,
            booking=booking,
            status=RefundStatus.SUBMITTED,
            readiness_state=EligibilityStatus.NOT_STARTED,
            payment_method_status="provided",  # literal — no enum exists for this field
            payment_method_value=payment_method,
            comments=comments,
            refund_reason=booking.cancellation_reason,
            **_audit_fields(created_by),
        )
        return self.add(refund)

    def update(self, refund: RefundRequest, payment_method: str | None, comments: str | None, updated_by: str) -> RefundRequest:
        if payment_method is not None:
            refund.payment_method_value = payment_method
            refund.payment_method_status = "provided"  # literal — no enum exists for this field
        if comments is not None:
            refund.comments = comments
        refund.updated_by = updated_by
        return refund

    def add_validation_result(self, refund: RefundRequest, validation_status: str, blocker_count: int, warning_count: int, validated_at, updated_by: str) -> ValidationResult:
        result = ValidationResult(
            refund_request=refund,
            validation_status=validation_status,
            blocker_count=blocker_count,
            warning_count=warning_count,
            validated_at=validated_at,
            **_audit_fields(updated_by),
        )
        return self.add(result)

    def add_eligibility_assessment(self, refund: RefundRequest, assessment_outcome, rationale_summary: str, confidence_level, assessed_at, updated_by: str) -> EligibilityAssessment:
        assessment = EligibilityAssessment(
            refund_request=refund,
            assessment_outcome=assessment_outcome,
            rationale_summary=rationale_summary,
            advisory_only=True,
            confidence_level=confidence_level,
            assessed_at=assessed_at,
            **_audit_fields(updated_by),
        )
        return self.add(assessment)

    def add_ai_summary(self, refund: RefundRequest, summary_text: str, generated_at, updated_by: str) -> AISummary:
        summary = AISummary(
            refund_request=refund,
            summary_text=summary_text,
            generated_at=generated_at,
            **_audit_fields(updated_by),
        )
        return self.add(summary)

    def add_audit_log(self, refund: RefundRequest, event_type: str, event_payload: str, actor: str) -> AuditLog:
        audit_log = AuditLog(
            refund_request=refund,
            event_type=event_type,
            event_payload=event_payload,
            event_actor=actor,
            **_audit_fields(actor),
        )
        return self.add(audit_log)
