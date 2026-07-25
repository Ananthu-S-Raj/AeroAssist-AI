from io import BytesIO

import pytest
from fastapi.testclient import TestClient


def _make_pdf_form_data(**kwargs):
    data = {}
    for k, v in kwargs.items():
        if k != "file":
            data[k] = v
    file_content = kwargs.get("file", b"%PDF-1.4 test content")
    filename = kwargs.get("filename", "test_policy.pdf")
    mime = kwargs.get("mime", "application/pdf")
    files = {"file": (filename, BytesIO(file_content), mime)}
    return data, files


class TestPolicyAPI:
    BASE = "/api/v1/policies"

    def test_upload_policy(self, client: TestClient):
        data, files = _make_pdf_form_data(
            policy_code="POL-API-001",
            title="API Test Policy",
            category="refund",
            version="1.0",
            effective_date="2026-01-01T00:00:00Z",
            uploaded_by="admin",
            description="Policy created via API",
        )
        response = client.post(self.BASE, data=data, files=files)
        assert response.status_code == 201
        body = response.json()
        assert body["success"] is True
        assert body["data"]["policy_code"] == "POL-API-001"

    def test_upload_policy_non_pdf_rejected(self, client: TestClient):
        data, files = _make_pdf_form_data(
            policy_code="POL-API-002",
            title="Bad Policy",
            category="refund",
            version="1.0",
            effective_date="2026-01-01T00:00:00Z",
            uploaded_by="admin",
            file=b"not a pdf at all",
            mime="text/plain",
            filename="bad.txt",
        )
        response = client.post(self.BASE, data=data, files=files)
        assert response.status_code == 400

    def test_list_policies(self, client: TestClient):
        response = client.get(self.BASE)
        assert response.status_code == 200

    def test_get_policy_metadata_not_found(self, client: TestClient):
        response = client.get(f"{self.BASE}/99999")
        assert response.status_code == 400

    def test_activate_policy_not_found(self, client: TestClient):
        response = client.patch(f"{self.BASE}/99999/activate")
        assert response.status_code == 400

    def test_archive_policy_not_found(self, client: TestClient):
        response = client.patch(f"{self.BASE}/99999/archive")
        assert response.status_code == 400

    def test_delete_policy_not_found(self, client: TestClient):
        response = client.delete(f"{self.BASE}/99999")
        assert response.status_code == 400
