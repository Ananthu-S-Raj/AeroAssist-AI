from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

E2E_PAYLOAD = {
    "passenger_name": "Sarah Johnson",
    "email": "sarah.johnson@example.com",
    "phone": "+91-9876543210",
    "pnr": "SJ45KL",
    "ticket_number": "0981234567890",
    "route_origin": "MAA",
    "route_destination": "LHR",
    "cancellation_reason": "Passenger requested voluntary cancellation",
    "payment_method": "VISA ending 4432",
    "comments": "E2E test for Sarah Johnson workflow",
    "booking_date": (datetime.now(UTC) - timedelta(days=45)).isoformat(),
    "departure_date": (datetime.now(UTC) + timedelta(days=35)).isoformat(),
    "cancellation_date": (datetime.now(UTC) - timedelta(days=10)).isoformat(),
    "original_ticket_fare": 42000.00,
    "base_fare": 34000.00,
    "airport_taxes": 4500.00,
    "fuel_surcharge": 1200.00,
    "convenience_fee": 300.00,
    "seat_selection_fee": 600.00,
    "meal_charges": 500.00,
    "baggage_charges": 700.00,
    "insurance_fee": 500.00,
    "processing_fee": 300.00,
    "booking_channel": "Website",
    "fare_class": "Economy Flex",
    "fare_type": "Flexi Saver",
    "currency": "INR",
    "airline": "IndiGo",
    "ticket_status": "Confirmed",
}


class TestSarahJohnsonWorkflow:
    def test_full_refund_workflow(self, client: TestClient):
        create_resp = client.post("/api/v1/refunds", json=E2E_PAYLOAD)
        assert create_resp.status_code == 201
        refund_data = create_resp.json()["data"]
        refund_id = refund_data["id"]
        assert refund_data["passenger_name"] == "Sarah Johnson"
        assert refund_data["pnr"] == "SJ45KL"
        assert refund_data["status"] == "Submitted"

        get_resp = client.get(f"/api/v1/refunds/{refund_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["data"]["id"] == refund_id

        validate_resp = client.post(f"/api/v1/refunds/{refund_id}/validate", json={"requested_by": "agent1"})
        assert validate_resp.status_code == 200

        update_resp = client.put(f"/api/v1/refunds/{refund_id}", json={
            "payment_method": "AMEX ending 1234",
            "comments": "Payment method updated during E2E",
        })
        assert update_resp.status_code == 200
        assert update_resp.json()["data"]["payment_method"] == "AMEX ending 1234"

        list_resp = client.get("/api/v1/refunds")
        assert list_resp.status_code == 200
        all_refunds = list_resp.json()["data"]["items"]
        assert any(r["id"] == refund_id for r in all_refunds)

    def test_document_upload_and_retrieval(self, client: TestClient):
        create_resp = client.post("/api/v1/refunds", json=E2E_PAYLOAD)
        refund_id = create_resp.json()["data"]["id"]

        from io import BytesIO
        files = {"file": ("ticket.pdf", BytesIO(b"%PDF-1.4 ticket content"), "application/pdf")}
        data = {"document_type": "ticket", "uploaded_by": "agent1", "notes": "E2E test upload"}
        doc_resp = client.post(f"/api/v1/refunds/{refund_id}/documents", data=data, files=files)
        assert doc_resp.status_code == 201
        doc_id = doc_resp.json()["data"]["id"]

        list_docs = client.get(f"/api/v1/refunds/{refund_id}/documents")
        assert list_docs.status_code == 200
        assert len(list_docs.json()["data"]["items"]) == 1

        get_doc = client.get(f"/api/v1/refunds/{refund_id}/documents/{doc_id}")
        assert get_doc.status_code == 200

        del_doc = client.delete(f"/api/v1/refunds/{refund_id}/documents/{doc_id}")
        assert del_doc.status_code == 200

    def test_eligibility_assessment(self, client: TestClient):
        create_resp = client.post("/api/v1/refunds", json=E2E_PAYLOAD)
        refund_id = create_resp.json()["data"]["id"]

        elig_resp = client.post("/api/v1/eligibility/assess", json={
            "refund_request_id": refund_id,
            "top_k": 5,
        })
        assert elig_resp.status_code == 200
        elig_data = elig_resp.json()["data"]
        assert elig_data["eligibility"] is not None
        assert elig_data["ai_mode"] is not None

    def test_policy_list(self, client: TestClient):
        resp = client.get("/api/v1/policies")
        assert resp.status_code == 200
