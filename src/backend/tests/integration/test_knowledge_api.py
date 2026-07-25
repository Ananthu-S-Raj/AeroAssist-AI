from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient


class TestKnowledgeAPI:
    def test_ingest_policy(self, client: TestClient, seeded_policy):
        fake_path = Path("/tmp/test_knowledge_api_ingest.pdf")
        try:
            fake_path.write_text("Fake PDF for ingest test.")
            seeded_policy.storage_path = str(fake_path)

            with patch("app.services.knowledge_service.PdfReader") as mock_reader:
                mock_page = MagicMock()
                mock_page.extract_text.return_value = "Policy content for testing."
                mock_reader.return_value.pages = [mock_page]

                response = client.post(f"/api/v1/policies/{seeded_policy.id}/chunks/ingest")
                assert response.status_code == 201
                body = response.json()
                assert body["success"] is True
                assert body["data"]["total"] > 0
        finally:
            if fake_path.exists():
                fake_path.unlink()

    def test_ingest_policy_not_found(self, client: TestClient):
        response = client.post("/api/v1/policies/99999/chunks/ingest")
        assert response.status_code == 400

    def test_list_chunks(self, client: TestClient, seeded_policy):
        response = client.get(f"/api/v1/policies/{seeded_policy.id}/chunks")
        assert response.status_code == 200

    def test_list_chunks_not_found(self, client: TestClient):
        response = client.get("/api/v1/policies/99999/chunks")
        assert response.status_code == 400

    def test_get_chunk_not_found(self, client: TestClient, seeded_policy):
        response = client.get(f"/api/v1/policies/{seeded_policy.id}/chunks/99999")
        assert response.status_code == 400

    def test_delete_chunks_not_found(self, client: TestClient):
        response = client.delete("/api/v1/policies/99999/chunks")
        assert response.status_code == 400

    def test_delete_chunks_success(self, client: TestClient, seeded_policy):
        response = client.delete(f"/api/v1/policies/{seeded_policy.id}/chunks")
        assert response.status_code == 200
