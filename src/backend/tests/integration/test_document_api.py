from io import BytesIO

import pytest
from fastapi.testclient import TestClient


class TestDocumentAPI:
    def test_upload_document(self, client: TestClient, seeded_refund):
        refund_id = seeded_refund.id
        files = {"file": ("boarding_pass.pdf", BytesIO(b"%PDF-1.4 boarding pass"), "application/pdf")}
        data = {"document_type": "ticket", "uploaded_by": "agent1", "notes": "Test upload"}
        response = client.post(f"/api/v1/refunds/{refund_id}/documents", data=data, files=files)
        assert response.status_code == 201
        body = response.json()
        assert body["success"] is True
        assert body["data"]["original_filename"] == "boarding_pass.pdf"

    def test_upload_document_refund_not_found(self, client: TestClient):
        files = {"file": ("doc.pdf", BytesIO(b"pdf content"), "application/pdf")}
        data = {"document_type": "ticket", "uploaded_by": "agent1"}
        response = client.post("/api/v1/refunds/99999/documents", data=data, files=files)
        assert response.status_code == 400

    def test_list_documents(self, client: TestClient, seeded_refund):
        refund_id = seeded_refund.id
        files = {"file": ("test.pdf", BytesIO(b"content"), "application/pdf")}
        data = {"document_type": "ticket", "uploaded_by": "agent1"}
        client.post(f"/api/v1/refunds/{refund_id}/documents", data=data, files=files)

        response = client.get(f"/api/v1/refunds/{refund_id}/documents")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True

    def test_get_document_metadata_not_found(self, client: TestClient, seeded_refund):
        response = client.get(f"/api/v1/refunds/{seeded_refund.id}/documents/99999")
        assert response.status_code == 400

    def test_delete_document_not_found(self, client: TestClient, seeded_refund):
        response = client.delete(f"/api/v1/refunds/{seeded_refund.id}/documents/99999")
        assert response.status_code == 400
