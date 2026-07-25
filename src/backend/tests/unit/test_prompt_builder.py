from unittest.mock import patch

import pytest

from app.core.exceptions import ApplicationError
from app.services.eligibility_service import PromptBuilder

PROMPTS_DIR = "app.services.eligibility_service.PROMPTS_DIR"
SYSTEM_PATH = "app.services.eligibility_service.PROMPTS_DIR / 'eligibility' / 'system.md'"


def test_build_success(mock_refund):
    builder = PromptBuilder()
    system_prompt = "You are a refund eligibility assistant."
    user_template = (
        "Policy: {{policy_context}}, Documents: {{documents_context}}, "
        "Name: {{passenger_name}}, PNR: {{pnr}}, Ticket: {{ticket_number}}, "
        "Route: {{route_origin}} to {{route_destination}}, "
        "Cancel Reason: {{cancellation_reason}}, Class: {{fare_class}}, "
        "Fare Type: {{fare_type}}, Booking: {{booking_date}}, "
        "Departure: {{departure_date}}, Cancel: {{cancellation_date}}, "
        "Days Before: {{days_before_departure}}, Payment: {{payment_method}}"
    )

    with (
        patch.object(builder, "_load_system", return_value=system_prompt),
        patch.object(builder, "_load_user_template", return_value=user_template),
    ):
        system, user = builder.build(mock_refund, "policy text", "doc text")

    assert system == system_prompt
    assert "Test Passenger" in user
    assert "TEST12" in user
    assert "0981234567890" in user
    assert "policy text" in user
    assert "doc text" in user


def test_build_missing_variables(mock_refund):
    builder = PromptBuilder()
    user_template = "Name: {{passenger_name}}, Missing: {{missing_var}}"

    with (
        patch.object(builder, "_load_system", return_value="system"),
        patch.object(builder, "_load_user_template", return_value=user_template),
    ):
        system, user = builder.build(mock_refund, "", "")

    assert "{{missing_var}}" in user


def test_load_system_not_found():
    builder = PromptBuilder()
    with (
        patch("pathlib.Path.exists", return_value=False),
        patch("pathlib.Path.read_text", side_effect=FileNotFoundError),
    ):
        with pytest.raises(ApplicationError):
            builder._load_system()


def test_load_user_template_not_found():
    builder = PromptBuilder()
    with patch.object(builder, "_load_system", return_value="system"):
        with (
            patch("pathlib.Path.exists", return_value=False),
        ):
            with pytest.raises(ApplicationError):
                builder._load_user_template()


def test_repair_prompt_fallback():
    builder = PromptBuilder()
    with patch("pathlib.Path.exists", return_value=False):
        repair = builder.load_repair_prompt()
        assert "Return ONLY valid JSON" in repair
        assert "Correct the JSON syntax" in repair


@pytest.fixture
def mock_refund():
    from datetime import UTC, datetime, timedelta
    from unittest.mock import MagicMock

    refund = MagicMock()
    refund.days_before_departure = 35

    passenger = MagicMock()
    passenger.full_name = "Test Passenger"
    passenger.email = "test@example.com"
    refund.passenger = passenger

    booking = MagicMock()
    booking.pnr = "TEST12"
    booking.ticket_number = "0981234567890"
    booking.route_origin = "MAA"
    booking.route_destination = "LHR"
    booking.cancellation_reason = "Voluntary cancellation"
    booking.fare_class = "Economy Flex"
    booking.fare_type = "Flexi Saver"
    booking.booking_date = datetime.now(UTC) - timedelta(days=45)
    booking.departure_date = datetime.now(UTC) + timedelta(days=45)
    booking.cancellation_date = datetime.now(UTC) - timedelta(days=10)
    refund.booking = booking

    refund.payment_method_value = "VISA ending 4432"
    return refund
