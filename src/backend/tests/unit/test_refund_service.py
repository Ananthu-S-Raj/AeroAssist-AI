from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ApplicationError
from app.schemas.refund_feature import (
    BookingPayload,
    PassengerPayload,
    RefundCreateRequest,
    RefundUpdateRequest,
)
from app.services.refund_service import RefundService, ValidationService


class TestValidationService:
    def setup_method(self):
        self.service = ValidationService()

    def _make_valid_payload(self) -> RefundCreateRequest:
        return RefundCreateRequest(
            passenger=PassengerPayload(full_name="John Doe", email="john@example.com", phone="+1234567890"),
            booking=BookingPayload(
                pnr="ABC123",
                ticket_number="1234567890",
                route_origin="JFK",
                route_destination="LAX",
                cancellation_reason="Change of plans",
                original_ticket_fare=Decimal("500.00"),
                base_fare=Decimal("400.00"),
                airport_taxes=Decimal("50.00"),
                fuel_surcharge=Decimal("30.00"),
                convenience_fee=Decimal("10.00"),
                seat_selection_fee=Decimal("0"),
                meal_charges=Decimal("0"),
                baggage_charges=Decimal("20.00"),
                insurance_fee=Decimal("15.00"),
                processing_fee=Decimal("25.00"),
                booking_date=datetime.now(UTC) - timedelta(days=10),
                departure_date=datetime.now(UTC) + timedelta(days=20),
                cancellation_date=datetime.now(UTC) - timedelta(days=1),
                booking_channel="Website",
                fare_class="Economy",
                fare_type="Standard",
            ),
            payment_method="Credit Card",
        )

    def test_analyze_passes(self):
        payload = self._make_valid_payload()
        result = self.service.analyze(payload, use_ai=False)
        assert len(result.missing_fields) == 0
        assert len(result.validation_issues) == 0
        assert "ready" in result.case_readiness_summary.lower()

    def test_analyze_blocking_issues(self):
        payload = self._make_valid_payload()
        payload.booking.pnr = "SHORT"
        result = self.service.analyze(payload, use_ai=False)
        blocking = [i for i in result.validation_issues if i.severity == "blocking"]
        assert len(blocking) > 0


class TestRefundService:
    def test_create_refund_success(self, db_session: Session):
        with patch("app.services.refund_service.EligibilityService") as mock_elig_cls:
            mock_elig = MagicMock()
            mock_elig_cls.return_value = mock_elig

            service = RefundService(session=db_session)

            now = datetime.now(UTC)
            payload = RefundCreateRequest(
                passenger_name="Alice Smith",
                email="alice@example.com",
                phone="+1234567890",
                pnr="ALI789",
                ticket_number="123456789012",
                route_origin="LHR",
                route_destination="DXB",
                cancellation_reason="Personal reasons",
                payment_method="VISA",
                comments="Test refund",
                booking_date=now - timedelta(days=30),
                departure_date=now + timedelta(days=30),
                cancellation_date=now - timedelta(days=5),
                original_ticket_fare=Decimal("60000.00"),
                base_fare=Decimal("50000.00"),
                airport_taxes=Decimal("5000.00"),
                fuel_surcharge=Decimal("2000.00"),
                convenience_fee=Decimal("500.00"),
                seat_selection_fee=Decimal("0"),
                meal_charges=Decimal("0"),
                baggage_charges=Decimal("1000.00"),
                insurance_fee=Decimal("0"),
                processing_fee=Decimal("500.00"),
                booking_channel="Website",
                fare_class="Economy",
                fare_type="Flexi",
                currency="INR",
            )

            result = service.create_refund(payload)

            assert result.passenger_name == "Alice Smith"
            assert result.email == "alice@example.com"
            assert result.pnr == "ALI789"
            assert result.status == "Submitted"
            assert result.request_id is not None

    def test_create_refund_handles_ai_failure(self, db_session: Session):
        with patch("app.services.refund_service.EligibilityService") as mock_elig_cls:
            mock_elig = MagicMock()
            mock_elig.assess.side_effect = Exception("AI down")
            mock_elig_cls.return_value = mock_elig

            service = RefundService(session=db_session)

            now = datetime.now(UTC)
            payload = RefundCreateRequest(
                passenger_name="Bob Jones",
                email="bob@example.com",
                pnr="BOB123",
                ticket_number="098765432112",
                route_origin="SFO",
                route_destination="JFK",
                cancellation_reason="Flight change",
                payment_method="Amex",
                booking_date=now - timedelta(days=20),
                departure_date=now + timedelta(days=20),
                cancellation_date=now - timedelta(days=3),
                original_ticket_fare=Decimal("30000.00"),
                base_fare=Decimal("25000.00"),
                airport_taxes=Decimal("2500.00"),
                fuel_surcharge=Decimal("1000.00"),
                convenience_fee=Decimal("300.00"),
                seat_selection_fee=Decimal("0"),
                meal_charges=Decimal("0"),
                baggage_charges=Decimal("500.00"),
                insurance_fee=Decimal("0"),
                processing_fee=Decimal("200.00"),
                booking_channel="Mobile",
                fare_class="Economy",
                fare_type="Standard",
            )

            result = service.create_refund(payload)

            assert result.passenger_name == "Bob Jones"
            assert result.ai_assessment.summary == "AI assessment unavailable."

    def test_get_refund_not_found(self, db_session: Session):
        with patch("app.services.refund_service.EligibilityService"):
            service = RefundService(session=db_session)
            with pytest.raises(ApplicationError):
                service.get_refund(999)

    def test_update_refund_not_found(self, db_session: Session):
        with patch("app.services.refund_service.EligibilityService"):
            service = RefundService(session=db_session)
            payload = RefundUpdateRequest(payment_method="New Card", comments="Updated")
            with pytest.raises(ApplicationError):
                service.update_refund(999, payload)

    def test_list_refunds_empty(self, db_session: Session):
        with patch("app.services.refund_service.EligibilityService"):
            service = RefundService(session=db_session)
            result = service.list_refunds()
            assert result == []
