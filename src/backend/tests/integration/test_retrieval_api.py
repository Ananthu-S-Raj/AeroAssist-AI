import pytest
from fastapi.testclient import TestClient


class TestRetrievalAPI:
    def test_search(self, client: TestClient, seeded_refund):
        payload = {"refund_request_id": seeded_refund.id, "top_k": 5}
        response = client.post("/api/v1/retrieval/search", json=payload)
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True

    def test_search_refund_not_found(self, client: TestClient):
        payload = {"refund_request_id": 99999, "top_k": 5}
        response = client.post("/api/v1/retrieval/search", json=payload)
        assert response.status_code == 400

    def test_search_invalid_payload(self, client: TestClient):
        response = client.post("/api/v1/retrieval/search", json={})
        assert response.status_code == 422
