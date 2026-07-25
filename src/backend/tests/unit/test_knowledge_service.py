from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ApplicationError
from app.services.knowledge_service import KnowledgeService


class TestKnowledgeService:
    def test_ingest_policy_not_found(self, db_session: Session):
        service = KnowledgeService(session=db_session)
        with pytest.raises(ApplicationError):
            service.ingest(999)

    def test_ingest_file_missing(self, db_session: Session, seeded_policy):
        service = KnowledgeService(session=db_session)
        with pytest.raises(ApplicationError):
            service.ingest(seeded_policy.id)

    def test_ingest_success(self, db_session: Session, seeded_policy):
        fake_pdf_path = Path("/tmp/test_policy_for_ingest.pdf")
        try:
            fake_pdf_path.write_text("Fake PDF content for testing ingestion pipeline.")

            seeded_policy.storage_path = str(fake_pdf_path)
            db_session.commit()

            with patch("app.services.knowledge_service.PdfReader") as mock_reader:
                mock_page = MagicMock()
                mock_page.extract_text.return_value = "Policy section 1. Refund rules apply."
                mock_reader.return_value.pages = [mock_page]

                service = KnowledgeService(session=db_session)
                result = service.ingest(seeded_policy.id)

            assert result.total > 0
            db_session.refresh(seeded_policy)
            assert seeded_policy.knowledge_base_status == "complete"
            assert seeded_policy.chunk_count == result.total
            assert seeded_policy.last_indexed_at is not None
        finally:
            if fake_pdf_path.exists():
                fake_pdf_path.unlink()

    def test_list_chunks_empty(self, db_session: Session, seeded_policy):
        service = KnowledgeService(session=db_session)
        result = service.list_chunks(seeded_policy.id)
        assert result.total == 0

    def test_list_chunks_policy_not_found(self, db_session: Session):
        service = KnowledgeService(session=db_session)
        with pytest.raises(ApplicationError):
            service.list_chunks(999)

    def test_get_chunk_not_found(self, db_session: Session, seeded_policy):
        service = KnowledgeService(session=db_session)
        with pytest.raises(ApplicationError):
            service.get_chunk(seeded_policy.id, 999)

    def test_get_chunk_policy_not_found(self, db_session: Session):
        service = KnowledgeService(session=db_session)
        with pytest.raises(ApplicationError):
            service.get_chunk(999, 1)

    def test_delete_chunks_policy_not_found(self, db_session: Session):
        service = KnowledgeService(session=db_session)
        with pytest.raises(ApplicationError):
            service.delete_chunks(999)

    def test_delete_chunks_success(self, db_session: Session, seeded_policy, seeded_chunk):
        service = KnowledgeService(session=db_session)

        result_before = service.list_chunks(seeded_policy.id)
        assert result_before.total == 1

        service.delete_chunks(seeded_policy.id)

        result_after = service.list_chunks(seeded_policy.id)
        assert result_after.total == 0

    def test_normalize_text(self):
        service = KnowledgeService.__new__(KnowledgeService)
        result = service._normalize_text("  Hello   World\n\nTest  ")
        assert result == "Hello World Test"

    def test_detect_section_title_matches(self):
        service = KnowledgeService.__new__(KnowledgeService)
        assert service._detect_section_title("Section 1.2 Refund Rules\nSome text") is not None
        assert service._detect_section_title("Article 5 Cancellation") is not None
        assert service._detect_section_title("Plain text without pattern") is None

    def test_find_split_point_paragraph(self):
        service = KnowledgeService.__new__(KnowledgeService)
        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        split = service._find_split_point(text, 15)
        assert split > 0

    def test_find_split_point_exact(self):
        service = KnowledgeService.__new__(KnowledgeService)
        text = "Short text"
        split = service._find_split_point(text, 100)
        assert split == len(text)
