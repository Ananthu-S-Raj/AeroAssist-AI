from unittest.mock import patch

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ApplicationError
from app.models.enums import DocumentType
from app.services.document_service import DocumentService


class TestDocumentService:
    def test_upload_rejects_unsupported_mime_type(self, db_session: Session, seeded_refund):
        service = DocumentService(session=db_session)
        with pytest.raises(ApplicationError):
            service.upload(
                refund_request_id=seeded_refund.id,
                document_type=DocumentType.OTHER,
                file_bytes=b"test content",
                original_filename="test.exe",
                mime_type="application/x-msdownload",
                uploaded_by="test_user",
            )

    def test_upload_rejects_nonexistent_refund(self, db_session: Session):
        service = DocumentService(session=db_session)
        with pytest.raises(ApplicationError):
            service.upload(
                refund_request_id=999,
                document_type=DocumentType.TICKET,
                file_bytes=b"PDF content",
                original_filename="ticket.pdf",
                mime_type="application/pdf",
                uploaded_by="test_user",
            )

    def test_upload_success(self, db_session: Session, seeded_refund):
        with patch("app.services.document_service.Path.write_bytes"):
            with patch("app.services.document_service.Path.mkdir"):
                service = DocumentService(session=db_session)
                result = service.upload(
                    refund_request_id=seeded_refund.id,
                    document_type=DocumentType.TICKET,
                    file_bytes=b"PDF content here",
                    original_filename="boarding_pass.pdf",
                    mime_type="application/pdf",
                    uploaded_by="agent1",
                    notes="Test upload",
                )

        assert result.refund_request_id == seeded_refund.id
        assert result.document_type == DocumentType.TICKET
        assert result.original_filename == "boarding_pass.pdf"
        assert result.mime_type == "application/pdf"
        assert result.file_size == 16
        assert result.uploaded_by == "agent1"
        assert result.notes == "Test upload"

    def test_list_by_refund_empty(self, db_session: Session):
        service = DocumentService(session=db_session)
        result = service.list_by_refund(999)
        assert result == []

    def test_get_metadata_not_found(self, db_session: Session):
        service = DocumentService(session=db_session)
        with pytest.raises(ApplicationError):
            service.get_metadata(999, 999)

    def test_delete_not_found(self, db_session: Session):
        service = DocumentService(session=db_session)
        with pytest.raises(ApplicationError):
            service.delete(999, 999)
