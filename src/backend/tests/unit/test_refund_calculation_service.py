from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from app.models.domain import Booking, RefundRequest
from app.services.refund_calculation_service import RefundCalculationService


def _make_booking(**kw) -> Booking:
    later = datetime.now(UTC) + timedelta(days=30)
    defaults = dict(
        id=1,
        original_ticket_fare=Decimal("42000.00"),
        base_fare=Decimal("34000.00"),
        airport_taxes=Decimal("4500.00"),
        fuel_surcharge=Decimal("1200.00"),
        convenience_fee=Decimal("300.00"),
        seat_selection_fee=Decimal("600.00"),
        meal_charges=Decimal("500.00"),
        baggage_charges=Decimal("700.00"),
        insurance_fee=Decimal("500.00"),
        processing_fee=Decimal("300.00"),
        booking_date=later - timedelta(days=45),
        departure_date=later,
        cancellation_date=later - timedelta(days=20),
        currency="INR",
        cancellation_reason="Voluntary cancellation",
    )
    defaults.update(kw)
    booking = MagicMock(spec=Booking)
    for k, v in defaults.items():
        setattr(booking, k, v)
    return booking


def _make_refund(**kw) -> RefundRequest:
    refund = MagicMock(spec=RefundRequest)
    for k, v in kw.items():
        setattr(refund, k, v)
    return refund


class TestRefundCalculationService:
    def setup_method(self):
        self.service = RefundCalculationService()

    def test_calculate_refund_standard(self):
        booking = _make_booking()
        refund = _make_refund()

        result = self.service.calculate_refund(booking, refund)

        assert result["original_fare"] == Decimal("42000.00")
        assert result["base_fare"] == Decimal("34000.00")
        assert result["taxes"] == Decimal("4500.00")
        assert result["penalty_amount"] == Decimal("8500.00")
        assert result["processing_fee"] == Decimal("300.00")
        assert result["final_refund"] > Decimal("0")
        assert result["days_before_departure"] == 20
        assert result["currency"] == "INR"

    def test_calculate_refund_above_30_days(self):
        later = datetime.now(UTC) + timedelta(days=30)
        booking = _make_booking(cancellation_date=later - timedelta(days=31))
        refund = _make_refund()
        result = self.service.calculate_refund(booking, refund)

        assert result["penalty_amount"] == Decimal("3400.00")
        assert "above 30 days" in result["policy_applied"]

    def test_calculate_refund_below_7_days(self):
        later = datetime.now(UTC) + timedelta(days=30)
        booking = _make_booking(cancellation_date=later - timedelta(days=5))
        refund = _make_refund()
        result = self.service.calculate_refund(booking, refund)

        assert result["penalty_amount"] == Decimal("20400.00")
        assert "below 7 days" in result["policy_applied"]

    def test_calculate_refund_no_show(self):
        booking = _make_booking(cancellation_reason="Passenger no show")
        refund = _make_refund()
        result = self.service.calculate_refund(booking, refund)

        assert result["penalty_amount"] == Decimal("34000.00")
        assert "No-show policy" in result["policy_applied"]

    def test_calculate_refund_15_30_days(self):
        later = datetime.now(UTC) + timedelta(days=30)
        booking = _make_booking(cancellation_date=later - timedelta(days=18))
        refund = _make_refund()
        result = self.service.calculate_refund(booking, refund)

        assert result["penalty_amount"] == Decimal("8500.00")
        assert "15 and 30 days" in result["policy_applied"]

    def test_calculate_refund_7_14_days(self):
        later = datetime.now(UTC) + timedelta(days=30)
        booking = _make_booking(cancellation_date=later - timedelta(days=10))
        refund = _make_refund()
        result = self.service.calculate_refund(booking, refund)

        assert result["penalty_amount"] == Decimal("13600.00")
        assert "7 and 14 days" in result["policy_applied"]

    def test_penalty_no_show_equals_base_fare(self):
        later = datetime.now(UTC) + timedelta(days=30)
        booking = _make_booking(base_fare=Decimal("100.00"), cancellation_reason="Passenger no show", cancellation_date=later - timedelta(days=1))
        refund = _make_refund()
        result = self.service.calculate_refund(booking, refund)
        assert result["penalty_amount"] == Decimal("100.00")
        assert "No-show policy" in result["policy_applied"]

    def test_negative_fare_raises_error(self):
        booking = _make_booking(base_fare=Decimal("-100"))
        refund = _make_refund()
        with pytest.raises(ValueError, match="Fare must be greater than zero"):
            self.service.calculate_refund(booking, refund)

    def test_departure_before_booking_raises_error(self):
        booking = _make_booking(
            booking_date=datetime.now(UTC) + timedelta(days=5),
            departure_date=datetime.now(UTC) + timedelta(days=2),
        )
        refund = _make_refund()
        with pytest.raises(ValueError, match="Departure date must be after booking date"):
            self.service.calculate_refund(booking, refund)

    def test_cancellation_after_departure_raises_error(self):
        booking = _make_booking(
            cancellation_date=datetime.now(UTC) + timedelta(days=35),
            departure_date=datetime.now(UTC) + timedelta(days=30),
        )
        refund = _make_refund()
        with pytest.raises(ValueError, match="Cancellation date must be before departure date"):
            self.service.calculate_refund(booking, refund)

    def test_quantize_method(self):
        result = self.service._quantize(Decimal("123.456"))
        assert result == Decimal("123.46")

    def test_penalty_percentage_by_days(self):
        assert self.service.get_penalty_percentage(35, "voluntary") == Decimal("10")
        assert self.service.get_penalty_percentage(20, "voluntary") == Decimal("25")
        assert self.service.get_penalty_percentage(10, "voluntary") == Decimal("40")
        assert self.service.get_penalty_percentage(3, "voluntary") == Decimal("60")
        assert self.service.get_penalty_percentage(0, "passenger no show") == Decimal("100")
