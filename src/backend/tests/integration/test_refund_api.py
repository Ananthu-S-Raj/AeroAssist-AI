from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient


REFUND_PAYLOAD = {
    "passenger_name": "Alice Smith",
    "email": "alice@example.com",
    "phone": "+1234567890",
    "pnr": "ALI789",
    "ticket_number": "123456789012",
    "route_origin": "LHR",
    "route_destination": "DXB",
    "cancellation_reason": "Personal reasons",
    "payment_method": "VISA",
    "comments": "Test refund",
    "booking_date": (datetime.now(UTC) - timedelta(days=30)).isoformat(),
    "departure_date": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
    "cancellation_date": (datetime.now(UTC) - timedelta(days=5)).isoformat(),
    "original_ticket_fare": 60000.00,
    "base_fare": 50000.00,
    "airport_taxes": 5000.00,
    "fuel_surcharge": 2000.00,
    "convenience_fee": 500.00,
    "seat_selection_fee": 0.00,
    "meal_charges": 0.00,
    "baggage_charges": 1000.00,
    "insurance_fee": 0.00,
    "processing_fee": 500.00,
    "booking_channel": "Website",
    "fare_class": "Economy",
    "fare_type": "Flexi",
    "currency": "INR",
}


class TestRefundAPI:
    def test_create_refund(self, client: TestClient):
        response = client.post("/api/v1/refunds", json=REFUND_PAYLOAD)
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["data"]["passenger_name"] == "Alice Smith"
        assert data["data"]["pnr"] == "ALI789"
        assert data["data"]["status"] is not None

    def test_create_refund_missing_required(self, client: TestClient):
        payload = REFUND_PAYLOAD.copy()
        payload.pop("payment_method")
        response = client.post("/api/v1/refunds", json=payload)
        assert response.status_code == 422

    def test_list_refunds(self, client: TestClient):
        client.post("/api/v1/refunds", json=REFUND_PAYLOAD)
        response = client.get("/api/v1/refunds")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]["items"]) > 0

    def test_get_refund(self, client: TestClient):
        create_resp = client.post("/api/v1/refunds", json=REFUND_PAYLOAD)
        refund_id = create_resp.json()["data"]["id"]

        response = client.get(f"/api/v1/refunds/{refund_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == refund_id

    def test_get_refund_not_found(self, client: TestClient):
        response = client.get("/api/v1/refunds/99999")
        assert response.status_code == 400

    def test_update_refund(self, client: TestClient):
        create_resp = client.post("/api/v1/refunds", json=REFUND_PAYLOAD)
        refund_id = create_resp.json()["data"]["id"]

        update_payload = {"payment_method": "AMEX", "comments": "Updated payment"}
        response = client.put(f"/api/v1/refunds/{refund_id}", json=update_payload)
        assert response.status_code == 200
        assert response.json()["data"]["payment_method"] == "AMEX"

    def test_validate_refund(self, client: TestClient):
        create_resp = client.post("/api/v1/refunds", json=REFUND_PAYLOAD)
        refund_id = create_resp.json()["data"]["id"]

        response = client.post(f"/api/v1/refunds/{refund_id}/validate", json={"requested_by": "agent1"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
