import pytest
from fastapi.testclient import TestClient


class TestHealthAPI:
    def test_health_endpoint(self, client: TestClient):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "healthy" in str(data).lower()
        assert "AeroAssist" in str(data)

    def test_root_endpoint(self, client: TestClient):
        response = client.get("/api/v1/")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["application"] is not None

    def test_version_endpoint(self, client: TestClient):
        response = client.get("/api/v1/version")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["version"] is not None
