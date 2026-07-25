from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient


class TestEligibilityAPI:
    def test_assess_eligibility(self, client: TestClient, seeded_refund):
        payload = {"refund_request_id": seeded_refund.id, "top_k": 5}
        response = client.post("/api/v1/eligibility/assess", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["eligibility"] is not None
        assert data["data"]["ai_mode"] == "llm"

    def test_assess_refund_not_found(self, client: TestClient):
        payload = {"refund_request_id": 99999, "top_k": 5}
        response = client.post("/api/v1/eligibility/assess", json=payload)
        assert response.status_code == 400

    def test_assess_invalid_payload(self, client: TestClient):
        response = client.post("/api/v1/eligibility/assess", json={})
        assert response.status_code == 422
