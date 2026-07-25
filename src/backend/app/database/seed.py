from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.domain import Booking, Passenger, RefundRequest, StatusHistory
from app.models.enums import EligibilityStatus, RefundStatus, UserRole

logger = get_logger(__name__)
SEED_ACTOR = "system_seed"
SEED_ROLE = UserRole.ADMINISTRATOR.value
AGENT_ROLE = UserRole.CUSTOMER_SERVICE_AGENT.value


SEED_CASES = [
    {
        "passenger_code": "PAX-SJ-001", "full_name": "Sarah Johnson", "email": "sarah.johnson@example.com", "phone": "+91-9876543210", "pnr": "SJ45KL", "ticket_number": "0981234567890", "route_origin": "MAA", "route_destination": "LHR", "cancellation_reason": "Passenger requested voluntary cancellation", "request_id": "REQ-2026-0001", "status": RefundStatus.SUBMITTED, "readiness_state": EligibilityStatus.INCOMPLETE, "payment_method_status": "missing", "payment_method_value": None, "comments": "Seeded Sarah Johnson refund request for domain verification.", "refund_reason": "Change in travel plans", "from_status": RefundStatus.DRAFT, "to_status": RefundStatus.SUBMITTED, "change_reason": "Initial seeded submission", "original_ticket_fare": 42000, "base_fare": 34000, "airport_taxes": 4500, "fuel_surcharge": 1200, "convenience_fee": 300, "seat_selection_fee": 600, "meal_charges": 500, "baggage_charges": 700, "insurance_fee": 500, "processing_fee": 300, "booking_date_offset_days": 45, "departure_offset_days": 45, "cancellation_offset_days": 10, "fare_class": "Economy Flex", "fare_type": "Flexi Saver", "booking_channel": "Website", "currency": "INR", "airline": "IndiGo", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-RM-002", "full_name": "Rahul Menon", "email": "rahul.menon@example.com", "phone": "+91-9876543211", "pnr": "RM62QP", "ticket_number": "0981234567891", "route_origin": "BLR", "route_destination": "DXB", "cancellation_reason": "Schedule conflict due to office event", "request_id": "REQ-2026-0002", "status": RefundStatus.SUBMITTED, "readiness_state": EligibilityStatus.READY, "payment_method_status": "available", "payment_method_value": "VISA ending 4432", "comments": "All booking details submitted and ready for review.", "refund_reason": "Business travel cancelled", "from_status": RefundStatus.DRAFT, "to_status": RefundStatus.SUBMITTED, "change_reason": "Refund request submitted by agent", "original_ticket_fare": 31500, "base_fare": 25500, "airport_taxes": 3500, "fuel_surcharge": 900, "convenience_fee": 250, "seat_selection_fee": 400, "meal_charges": 450, "baggage_charges": 600, "insurance_fee": 350, "processing_fee": 250, "booking_date_offset_days": 38, "departure_offset_days": 38, "cancellation_offset_days": 12, "fare_class": "Economy Standard", "fare_type": "Saver Plus", "booking_channel": "Mobile App", "currency": "INR", "airline": "Emirates", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-AP-003", "full_name": "Ananya Patel", "email": "ananya.patel@example.com", "phone": "+91-9876543212", "pnr": "AP74MN", "ticket_number": "0981234567892", "route_origin": "HYD", "route_destination": "SIN", "cancellation_reason": "Visa not approved in time", "request_id": "REQ-2026-0003", "status": RefundStatus.VALIDATION_PENDING, "readiness_state": EligibilityStatus.MANUAL_REVIEW_REQUIRED, "payment_method_status": "available", "payment_method_value": "Mastercard ending 2271", "comments": "Requires visa-related policy exception review.", "refund_reason": "Unable to travel due to visa delay", "from_status": RefundStatus.SUBMITTED, "to_status": RefundStatus.VALIDATION_PENDING, "change_reason": "Validation triggered for exception scenario", "original_ticket_fare": 28750, "base_fare": 22800, "airport_taxes": 3100, "fuel_surcharge": 850, "convenience_fee": 220, "seat_selection_fee": 350, "meal_charges": 420, "baggage_charges": 550, "insurance_fee": 300, "processing_fee": 225, "booking_date_offset_days": 52, "departure_offset_days": 52, "cancellation_offset_days": 18, "fare_class": "Economy Flex", "fare_type": "Flexi Saver", "booking_channel": "Website", "currency": "INR", "airline": "Singapore Airlines", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-DR-004", "full_name": "Divya Reddy", "email": "divya.reddy@example.com", "phone": "+91-9876543213", "pnr": "DR88XY", "ticket_number": "0981234567893", "route_origin": "DEL", "route_destination": "BOM", "cancellation_reason": "Passenger rebooked to another date", "request_id": "REQ-2026-0004", "status": RefundStatus.WAITING_FOR_PASSENGER, "readiness_state": EligibilityStatus.INCOMPLETE, "payment_method_status": "missing", "payment_method_value": None, "comments": "Awaiting original payment confirmation from passenger.", "refund_reason": "Date change requested", "from_status": RefundStatus.SUBMITTED, "to_status": RefundStatus.WAITING_FOR_PASSENGER, "change_reason": "Follow-up required for missing payment details", "original_ticket_fare": 14500, "base_fare": 11200, "airport_taxes": 1800, "fuel_surcharge": 450, "convenience_fee": 180, "seat_selection_fee": 250, "meal_charges": 220, "baggage_charges": 300, "insurance_fee": 200, "processing_fee": 175, "booking_date_offset_days": 28, "departure_offset_days": 28, "cancellation_offset_days": 6, "fare_class": "Economy Lite", "fare_type": "Saver", "booking_channel": "Travel Desk", "currency": "INR", "airline": "Air India", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-VS-005", "full_name": "Vikram Singh", "email": "vikram.singh@example.com", "phone": "+91-9876543214", "pnr": "VS11GH", "ticket_number": "0981234567894", "route_origin": "CCU", "route_destination": "BKK", "cancellation_reason": "Medical emergency in family", "request_id": "REQ-2026-0005", "status": RefundStatus.READY_FOR_REVIEW, "readiness_state": EligibilityStatus.ADVISORY_ELIGIBLE, "payment_method_status": "available", "payment_method_value": "UPI-ref-vikram-8891", "comments": "Medical documents submitted and validated.", "refund_reason": "Emergency cancellation", "from_status": RefundStatus.VALIDATION_PENDING, "to_status": RefundStatus.READY_FOR_REVIEW, "change_reason": "Case completed validation checks", "original_ticket_fare": 24800, "base_fare": 19800, "airport_taxes": 2600, "fuel_surcharge": 700, "convenience_fee": 200, "seat_selection_fee": 300, "meal_charges": 350, "baggage_charges": 450, "insurance_fee": 275, "processing_fee": 220, "booking_date_offset_days": 41, "departure_offset_days": 41, "cancellation_offset_days": 20, "fare_class": "Economy Flex", "fare_type": "Flexi Saver", "booking_channel": "Website", "currency": "INR", "airline": "Thai Airways", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-NK-006", "full_name": "Neha Kapoor", "email": "neha.kapoor@example.com", "phone": "+91-9876543215", "pnr": "NK90TR", "ticket_number": "0981234567895", "route_origin": "MAA", "route_destination": "SYD", "cancellation_reason": "Route disruption by airline", "request_id": "REQ-2026-0006", "status": RefundStatus.ASSIGNED, "readiness_state": EligibilityStatus.ADVISORY_ELIGIBLE, "payment_method_status": "available", "payment_method_value": "AMEX ending 9001", "comments": "Assigned to refund reviewer after disruption validation.", "refund_reason": "Airline schedule disruption", "from_status": RefundStatus.READY_FOR_REVIEW, "to_status": RefundStatus.ASSIGNED, "change_reason": "Assigned to refund review queue", "original_ticket_fare": 56200, "base_fare": 45800, "airport_taxes": 5200, "fuel_surcharge": 1700, "convenience_fee": 350, "seat_selection_fee": 650, "meal_charges": 800, "baggage_charges": 950, "insurance_fee": 550, "processing_fee": 325, "booking_date_offset_days": 60, "departure_offset_days": 60, "cancellation_offset_days": 22, "fare_class": "Premium Economy", "fare_type": "Flexi Saver", "booking_channel": "Corporate Portal", "currency": "INR", "airline": "Qantas", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-AS-007", "full_name": "Arjun Sharma", "email": "arjun.sharma@example.com", "phone": "+91-9876543216", "pnr": "AS55LK", "ticket_number": "0981234567896", "route_origin": "PNQ", "route_destination": "GOI", "cancellation_reason": "Passenger no longer travelling", "request_id": "REQ-2026-0007", "status": RefundStatus.UNDER_REVIEW, "readiness_state": EligibilityStatus.ADVISORY_INELIGIBLE, "payment_method_status": "available", "payment_method_value": "NetBanking-HDFC-1209", "comments": "Low-fare class appears non-refundable under current policy.", "refund_reason": "Personal plan change", "from_status": RefundStatus.ASSIGNED, "to_status": RefundStatus.UNDER_REVIEW, "change_reason": "Reviewer started policy evaluation", "original_ticket_fare": 9800, "base_fare": 7600, "airport_taxes": 1200, "fuel_surcharge": 300, "convenience_fee": 150, "seat_selection_fee": 200, "meal_charges": 180, "baggage_charges": 220, "insurance_fee": 120, "processing_fee": 150, "booking_date_offset_days": 21, "departure_offset_days": 21, "cancellation_offset_days": 1, "fare_class": "Economy Lite", "fare_type": "Saver", "booking_channel": "Website", "currency": "INR", "airline": "IndiGo", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-MI-008", "full_name": "Meera Iyer", "email": "meera.iyer@example.com", "phone": "+91-9876543217", "pnr": "MI33OP", "ticket_number": "0981234567897", "route_origin": "COK", "route_destination": "KUL", "cancellation_reason": "Passenger cancelled after event postponement", "request_id": "REQ-2026-0008", "status": RefundStatus.APPROVED, "readiness_state": EligibilityStatus.ADVISORY_ELIGIBLE, "payment_method_status": "available", "payment_method_value": "Wallet-PayTM-5521", "comments": "Approved by refund reviewer based on flexible fare.", "refund_reason": "Event postponed", "from_status": RefundStatus.UNDER_REVIEW, "to_status": RefundStatus.APPROVED, "change_reason": "Reviewer approved refund request", "original_ticket_fare": 22400, "base_fare": 17600, "airport_taxes": 2500, "fuel_surcharge": 650, "convenience_fee": 190, "seat_selection_fee": 275, "meal_charges": 320, "baggage_charges": 380, "insurance_fee": 225, "processing_fee": 210, "booking_date_offset_days": 34, "departure_offset_days": 34, "cancellation_offset_days": 16, "fare_class": "Economy Flex", "fare_type": "Flexi Saver", "booking_channel": "Mobile App", "currency": "INR", "airline": "Malaysia Airlines", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-KD-009", "full_name": "Karthik Das", "email": "karthik.das@example.com", "phone": "+91-9876543218", "pnr": "KD77UV", "ticket_number": "0981234567898", "route_origin": "TRV", "route_destination": "AUH", "cancellation_reason": "Duplicate booking created by passenger", "request_id": "REQ-2026-0009", "status": RefundStatus.REJECTED, "readiness_state": EligibilityStatus.ADVISORY_INELIGIBLE, "payment_method_status": "available", "payment_method_value": "VISA ending 1048", "comments": "Rejected due to non-refundable class and late cancellation.", "refund_reason": "Duplicate booking", "from_status": RefundStatus.UNDER_REVIEW, "to_status": RefundStatus.REJECTED, "change_reason": "Reviewer rejected request based on fare rules", "original_ticket_fare": 26800, "base_fare": 21200, "airport_taxes": 2800, "fuel_surcharge": 760, "convenience_fee": 210, "seat_selection_fee": 325, "meal_charges": 330, "baggage_charges": 420, "insurance_fee": 240, "processing_fee": 215, "booking_date_offset_days": 24, "departure_offset_days": 24, "cancellation_offset_days": 3, "fare_class": "Economy Standard", "fare_type": "Saver Plus", "booking_channel": "Travel Agent", "currency": "INR", "airline": "Etihad", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-PS-010", "full_name": "Priya Subramanian", "email": "priya.subramanian@example.com", "phone": "+91-9876543219", "pnr": "PS19AB", "ticket_number": "0981234567899", "route_origin": "AMD", "route_destination": "DEL", "cancellation_reason": "Corporate travel cancelled by employer", "request_id": "REQ-2026-0010", "status": RefundStatus.REFUND_PROCESSED, "readiness_state": EligibilityStatus.ADVISORY_ELIGIBLE, "payment_method_status": "available", "payment_method_value": "Corporate card ending 6710", "comments": "Refund processed back to original payment source.", "refund_reason": "Employer travel cancellation", "from_status": RefundStatus.APPROVED, "to_status": RefundStatus.REFUND_PROCESSED, "change_reason": "Finance processed approved refund", "original_ticket_fare": 16200, "base_fare": 12600, "airport_taxes": 1900, "fuel_surcharge": 480, "convenience_fee": 170, "seat_selection_fee": 210, "meal_charges": 240, "baggage_charges": 320, "insurance_fee": 180, "processing_fee": 180, "booking_date_offset_days": 32, "departure_offset_days": 32, "cancellation_offset_days": 9, "fare_class": "Economy Standard", "fare_type": "Flexi Saver", "booking_channel": "Corporate Portal", "currency": "INR", "airline": "Vistara", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-SB-011", "full_name": "Sanjay Bhat", "email": "sanjay.bhat@example.com", "phone": "+91-9876543220", "pnr": "SB28CD", "ticket_number": "0981234567800", "route_origin": "IXC", "route_destination": "JAI", "cancellation_reason": "Passenger cancelled due to illness", "request_id": "REQ-2026-0011", "status": RefundStatus.CLOSED, "readiness_state": EligibilityStatus.ADVISORY_ELIGIBLE, "payment_method_status": "available", "payment_method_value": "Cash voucher reference CV-2208", "comments": "Refund completed and case closed with final notes.", "refund_reason": "Illness-related travel cancellation", "from_status": RefundStatus.REFUND_PROCESSED, "to_status": RefundStatus.CLOSED, "change_reason": "Case closed after refund confirmation", "original_ticket_fare": 11800, "base_fare": 9100, "airport_taxes": 1450, "fuel_surcharge": 360, "convenience_fee": 145, "seat_selection_fee": 180, "meal_charges": 160, "baggage_charges": 240, "insurance_fee": 140, "processing_fee": 160, "booking_date_offset_days": 29, "departure_offset_days": 29, "cancellation_offset_days": 11, "fare_class": "Economy Flex", "fare_type": "Flexi Saver", "booking_channel": "Website", "currency": "INR", "airline": "SpiceJet", "ticket_status": "Confirmed"},
    {
        "passenger_code": "PAX-KR-012", "full_name": "Keerthana Ravi", "email": "keerthana.ravi@example.com", "phone": "+91-9876543221", "pnr": "KR41EF", "ticket_number": "0981234567801", "route_origin": "MAA", "route_destination": "CMB", "cancellation_reason": "Passenger changed travel plan after family event update", "request_id": "REQ-2026-0012", "status": RefundStatus.SUBMITTED, "readiness_state": EligibilityStatus.READY, "payment_method_status": "available", "payment_method_value": "UPI - keerthana.ravi@upi", "comments": "UPI payment confirmed and refund request submitted for review.", "refund_reason": "Travel plan changed", "from_status": RefundStatus.DRAFT, "to_status": RefundStatus.SUBMITTED, "change_reason": "Seeded refund request for Keerthana Ravi", "original_ticket_fare": 19600, "base_fare": 15400, "airport_taxes": 2100, "fuel_surcharge": 550, "convenience_fee": 185, "seat_selection_fee": 240, "meal_charges": 260, "baggage_charges": 340, "insurance_fee": 190, "processing_fee": 195, "booking_date_offset_days": 36, "departure_offset_days": 36, "cancellation_offset_days": 13, "fare_class": "Economy Flex", "fare_type": "Flexi Saver", "booking_channel": "Website", "currency": "INR", "airline": "SriLankan Airlines", "ticket_status": "Confirmed"},
]


def seed_database(session: Session) -> None:
    """Seed the database incrementally by inserting only missing request IDs."""
    existing_request_ids = set(session.scalars(select(RefundRequest.request_id)).all())
    seed_timestamp = datetime.now(UTC)
    records_to_add = []
    inserted_request_ids: list[str] = []

    for case in SEED_CASES:
        if case["request_id"] in existing_request_ids:
            continue

        passenger = Passenger(
            passenger_code=case["passenger_code"],
            full_name=case["full_name"],
            email=case["email"],
            phone=case["phone"],
            data_classification="confidential",
            created_by=SEED_ACTOR,
            updated_by=SEED_ACTOR,
            actor_role=SEED_ROLE,
        )
        departure_date = seed_timestamp.replace(microsecond=0) + timedelta(days=case["departure_offset_days"])
        booking_date = departure_date - timedelta(days=case["booking_date_offset_days"])
        cancellation_date = departure_date - timedelta(days=case["cancellation_offset_days"])

        booking = Booking(
            passenger=passenger,
            pnr=case["pnr"],
            ticket_number=case["ticket_number"],
            route_origin=case["route_origin"],
            route_destination=case["route_destination"],
            cancellation_reason=case["cancellation_reason"],
            original_ticket_fare=case["original_ticket_fare"],
            base_fare=case["base_fare"],
            airport_taxes=case["airport_taxes"],
            fuel_surcharge=case["fuel_surcharge"],
            convenience_fee=case["convenience_fee"],
            seat_selection_fee=case["seat_selection_fee"],
            meal_charges=case["meal_charges"],
            baggage_charges=case["baggage_charges"],
            insurance_fee=case["insurance_fee"],
            processing_fee=case["processing_fee"],
            booking_date=booking_date,
            departure_date=departure_date,
            cancellation_date=cancellation_date,
            booking_channel=case["booking_channel"],
            fare_class=case["fare_class"],
            fare_type=case["fare_type"],
            currency=case["currency"],
            airline=case["airline"],
            ticket_status=case["ticket_status"],
            created_by=SEED_ACTOR,
            updated_by=SEED_ACTOR,
            actor_role=SEED_ROLE,
        )
        refund_request = RefundRequest(
            request_id=case["request_id"],
            passenger=passenger,
            booking=booking,
            status=case["status"],
            readiness_state=case["readiness_state"],
            payment_method_status=case["payment_method_status"],
            payment_method_value=case["payment_method_value"],
            comments=case["comments"],
            refund_reason=case["refund_reason"],
            original_fare=case["original_ticket_fare"],
            base_fare=case["base_fare"],
            taxes=case["airport_taxes"],
            processing_fee=case["processing_fee"],
            currency=case["currency"],
            created_by=SEED_ACTOR,
            updated_by=SEED_ACTOR,
            actor_role=AGENT_ROLE,
        )
        status_history = StatusHistory(
            refund_request=refund_request,
            from_status=case["from_status"],
            to_status=case["to_status"],
            changed_at=seed_timestamp,
            change_reason=case["change_reason"],
            created_by=SEED_ACTOR,
            updated_by=SEED_ACTOR,
            actor_role=AGENT_ROLE,
        )
        records_to_add.extend([passenger, booking, refund_request, status_history])
        inserted_request_ids.append(case["request_id"])

    if not records_to_add:
        logger.info(
            "database_seed_skipped",
            extra={"reason": "all_seed_requests_already_exist", "seed_request_count": len(SEED_CASES)},
        )
        return

    session.add_all(records_to_add)
    session.commit()
    logger.info(
        "database_seed_completed",
        extra={
            "seeded_requests": len(inserted_request_ids),
            "inserted_request_ids": inserted_request_ids,
            "total_seed_catalog": len(SEED_CASES),
        },
    )
