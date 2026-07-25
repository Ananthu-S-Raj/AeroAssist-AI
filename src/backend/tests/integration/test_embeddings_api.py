import pytest
from fastapi.testclient import TestClient


class TestEmbeddingsAPI:
    def test_embedding_status_no_policy(self, client: TestClient):
        response = client.get("/api/v1/policies/99999/embeddings/status")
        assert response.status_code == 400

    def test_delete_embeddings_no_policy(self, client: TestClient):
        response = client.delete("/api/v1/policies/99999/embeddings")
        assert response.status_code == 400

    def test_generate_embeddings_no_chunks(self, client: TestClient, seeded_policy):
        response = client.post(f"/api/v1/policies/{seeded_policy.id}/embeddings")
        assert response.status_code == 400
