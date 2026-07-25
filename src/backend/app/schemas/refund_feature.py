from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PassengerPayload(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=255)
    phone: str | None = Field(default=None, max_length=30)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.strip()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError("Email must be a valid email address.")
        return normalized


from decimal import Decimal


class BookingPayload(BaseModel):
    pnr: str = Field(min_length=6, max_length=6)
    ticket_number: str = Field(min_length=10, max_length=14)
    route_origin: str = Field(min_length=3, max_length=10)
    route_destination: str = Field(min_length=3, max_length=10)
    cancellation_reason: str = Field(min_length=3, max_length=255)
    original_ticket_fare: Decimal = Field(gt=0)
    base_fare: Decimal = Field(gt=0)
    airport_taxes: Decimal = Field(ge=0)
    fuel_surcharge: Decimal = Field(ge=0)
    convenience_fee: Decimal = Field(ge=0)
    seat_selection_fee: Decimal = Field(ge=0)
    meal_charges: Decimal = Field(ge=0)
    baggage_charges: Decimal = Field(ge=0)
    insurance_fee: Decimal = Field(ge=0)
    processing_fee: Decimal = Field(ge=0)
    booking_date: datetime
    departure_date: datetime
    cancellation_date: datetime
    currency: str = Field(default="INR", max_length=3)
    booking_channel: str = Field(min_length=2, max_length=50)
    fare_class: str = Field(min_length=2, max_length=50)
    fare_type: str = Field(min_length=2, max_length=50)
    airline: str | None = Field(default=None, max_length=50)
    ticket_status: str | None = Field(default=None, max_length=50)
    refund_status: str | None = Field(default=None, max_length=50)
    payment_method: str | None = Field(default=None, max_length=50)

    @field_validator("pnr")
    @classmethod
    def validate_pnr(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not normalized.isalnum() or len(normalized) != 6:
            raise ValueError("PNR must be a 6-character alphanumeric value.")
        return normalized

    @field_validator("ticket_number")
    @classmethod
    def validate_ticket_number(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized.isdigit() or not 10 <= len(normalized) <= 14:
            raise ValueError("Ticket number must contain 10 to 14 digits.")
        return normalized


class RefundCreateRequest(BaseModel):
    passenger: PassengerPayload | None = None
    booking: BookingPayload | None = None
    passenger_name: str | None = Field(default=None, min_length=2, max_length=120)
    email: str | None = Field(default=None, min_length=5, max_length=255)
    phone: str | None = Field(default=None, max_length=30)
    pnr: str | None = Field(default=None, min_length=6, max_length=6)
    ticket_number: str | None = Field(default=None, min_length=10, max_length=14)
    route_origin: str | None = Field(default=None, min_length=3, max_length=10)
    route_destination: str | None = Field(default=None, min_length=3, max_length=10)
    cancellation_reason: str | None = Field(default=None, min_length=3, max_length=255)
    payment_method: str = Field(min_length=2, max_length=120)
    comments: str | None = Field(default=None, max_length=1000)
    submitted_by: str = Field(default="customer_service_agent", max_length=120)

    original_ticket_fare: Decimal | None = Field(default=None, gt=0)
    base_fare: Decimal | None = Field(default=None, gt=0)
    airport_taxes: Decimal | None = Field(default=None, ge=0)
    fuel_surcharge: Decimal | None = Field(default=None, ge=0)
    convenience_fee: Decimal | None = Field(default=None, ge=0)
    seat_selection_fee: Decimal | None = Field(default=None, ge=0)
    meal_charges: Decimal | None = Field(default=None, ge=0)
    baggage_charges: Decimal | None = Field(default=None, ge=0)
    insurance_fee: Decimal | None = Field(default=None, ge=0)
    processing_fee: Decimal | None = Field(default=None, ge=0)
    booking_date: datetime | None = Field(default=None)
    departure_date: datetime | None = Field(default=None)
    cancellation_date: datetime | None = Field(default=None)
    currency: str | None = Field(default="INR", max_length=3)
    booking_channel: str | None = Field(default=None, max_length=50)
    fare_class: str | None = Field(default=None, max_length=50)
    fare_type: str | None = Field(default=None, max_length=50)
    airline: str | None = Field(default=None, max_length=50)
    ticket_status: str | None = Field(default=None, max_length=50)
    refund_status: str | None = Field(default=None, max_length=50)

    @field_validator("email")
    @classmethod
    def validate_optional_email(cls, value: str | None) -> str | None:
        if value is None:
            return value
        normalized = value.strip()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError("Email must be a valid email address.")
        return normalized

    @field_validator("pnr")
    @classmethod
    def validate_optional_pnr(cls, value: str | None) -> str | None:
        if value is None:
            return value
        normalized = value.strip().upper()
        if not normalized.isalnum() or len(normalized) != 6:
            raise ValueError("PNR must be a 6-character alphanumeric value.")
        return normalized

    @field_validator("ticket_number")
    @classmethod
    def validate_optional_ticket_number(cls, value: str | None) -> str | None:
        if value is None:
            return value
        normalized = value.strip()
        if not normalized.isdigit() or not 10 <= len(normalized) <= 14:
            raise ValueError("Ticket number must contain 10 to 14 digits.")
        return normalized


class RefundUpdateRequest(BaseModel):
    payment_method: str | None = Field(default=None, min_length=2, max_length=120)
    comments: str | None = Field(default=None, max_length=1000)


class RefundValidationRequest(BaseModel):
    requested_by: str = Field(default="customer_service_agent", max_length=120)


class ValidationIssueResponse(BaseModel):
    field_name: str
    message: str
    severity: str


class RefundValidationResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    missing_fields: list[str]
    validation_issues: list[ValidationIssueResponse]
    eligibility_summary: str
    case_readiness_summary: str
    ai_mode: str


class RefundCalculationDetails(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    original_fare: Decimal | None = None
    base_fare: Decimal | None = None
    taxes: Decimal | None = None
    fuel_surcharge: Decimal | None = None
    penalty_amount: Decimal | None = None
    processing_fee: Decimal | None = None
    refundable_amount: Decimal | None = None
    non_refundable_amount: Decimal | None = None
    final_refund: Decimal | None = None
    policy_applied: str | None = None
    days_before_departure: int | None = None
    calculation_timestamp: datetime | None = None
    currency: str | None = None


class RefundAIAssessment(BaseModel):
    policy_used: str | None = None
    summary: str | None = None
    confidence: int | None = None


class RefundResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    request_id: str
    passenger_name: str
    email: str | None
    pnr: str
    ticket_number: str
    route_origin: str
    route_destination: str
    status: str
    readiness_state: str
    payment_method: str | None
    comments: str | None
    created_at: datetime | None
    updated_at: datetime | None
    validation_result: RefundValidationResultResponse | None = None
    refund_calculation: RefundCalculationDetails | None = None
    ai_assessment: RefundAIAssessment | None = None


class RefundListResponse(BaseModel):
    items: list[RefundResponse]
    total: int


class RefundValidationApiResponse(BaseModel):
    refund: RefundResponse
    validation: RefundValidationResultResponse


class AIAnalysisResult(BaseModel):
    missing_fields: list[str]
    eligibility_summary: str
    case_readiness_summary: str
    ai_mode: str
    raw_response: dict[str, Any] | None = None
