from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal, ROUND_HALF_UP

from app.models.domain import Booking, RefundRequest

TWOPLACES = Decimal("0.01")


class RefundCalculationService:
    def calculate_refund(self, booking: Booking, refund_request: RefundRequest) -> dict:
        self._validate_booking_inputs(booking)

        days_before_departure = (booking.departure_date.date() - booking.cancellation_date.date()).days
        penalty_percentage = self.get_penalty_percentage(days_before_departure, booking.cancellation_reason)
        penalty_amount = self._quantize(booking.base_fare * (penalty_percentage / Decimal("100")))

        refundable_amount = self._quantize(
            booking.airport_taxes
            + booking.baggage_charges
            + booking.meal_charges
            + max(booking.base_fare - penalty_amount, Decimal("0.00"))
        )
        non_refundable_amount = self._quantize(
            booking.convenience_fee + booking.insurance_fee + booking.seat_selection_fee
        )
        final_refund = self._quantize(max(refundable_amount - booking.processing_fee, Decimal("0.00")))

        if penalty_amount > booking.base_fare:
            raise ValueError("Penalty cannot exceed base fare.")
        if final_refund < Decimal("0.00"):
            raise ValueError("Refund cannot be negative.")

        return {
            "original_fare": self._quantize(booking.original_ticket_fare),
            "base_fare": self._quantize(booking.base_fare),
            "taxes": self._quantize(booking.airport_taxes),
            "penalty_amount": penalty_amount,
            "processing_fee": self._quantize(booking.processing_fee),
            "refundable_amount": refundable_amount,
            "non_refundable_amount": non_refundable_amount,
            "final_refund": final_refund,
            "policy_applied": self.get_refund_policy(days_before_departure, penalty_percentage),
            "days_before_departure": days_before_departure,
            "calculation_timestamp": datetime.now(UTC),
            "currency": booking.currency,
        }

    def _validate_booking_inputs(self, booking: Booking) -> None:
        if booking.departure_date <= booking.booking_date:
            raise ValueError("Departure date must be after booking date.")
        if booking.cancellation_date >= booking.departure_date:
            raise ValueError("Cancellation date must be before departure date.")
        if booking.original_ticket_fare <= Decimal("0") or booking.base_fare <= Decimal("0"):
            raise ValueError("Fare must be greater than zero.")
        non_negative_fields = [
            booking.airport_taxes,
            booking.fuel_surcharge,
            booking.convenience_fee,
            booking.seat_selection_fee,
            booking.meal_charges,
            booking.baggage_charges,
            booking.insurance_fee,
            booking.processing_fee,
        ]
        if any(value < Decimal("0") for value in non_negative_fields):
            raise ValueError("Taxes and ancillary charges must be zero or greater.")

    def get_penalty_percentage(self, days_before_departure: int, cancellation_reason: str) -> Decimal:
        normalized_reason = cancellation_reason.strip().lower()
        if normalized_reason == "passenger no show":
            return Decimal("100")
        if days_before_departure > 30:
            return Decimal("10")
        if 15 <= days_before_departure <= 30:
            return Decimal("25")
        if 7 <= days_before_departure <= 14:
            return Decimal("40")
        return Decimal("60")

    def get_refund_policy(self, days_before_departure: int, penalty_percentage: Decimal) -> str:
        if penalty_percentage == Decimal("100"):
            return "No-show policy applied: 100% base fare penalty."
        if days_before_departure > 30:
            return "Cancellation above 30 days: 10% base fare penalty."
        if 15 <= days_before_departure <= 30:
            return "Cancellation between 15 and 30 days: 25% base fare penalty."
        if 7 <= days_before_departure <= 14:
            return "Cancellation between 7 and 14 days: 40% base fare penalty."
        return "Cancellation below 7 days: 60% base fare penalty."

    def _quantize(self, value: Decimal) -> Decimal:
        return value.quantize(TWOPLACES, rounding=ROUND_HALF_UP)

