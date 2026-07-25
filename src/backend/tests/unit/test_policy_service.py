from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import patch

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ApplicationError
from app.models.enums import PolicyCategory, PolicyStatus
from app.services.policy_service import PolicyService


class TestPolicyService:
    def test_upload_rejects_non_pdf(self, db_session: Session):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.upload(
                policy_code="POL-001",
                title="Test",
                category=PolicyCategory.REFUND,
                version="1.0",
                effective_date=datetime.now(UTC),
                file_bytes=b"not pdf",
                original_filename="test.txt",
                mime_type="text/plain",
                uploaded_by="admin",
            )

    def test_upload_duplicate_version(self, db_session: Session, seeded_policy):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.upload(
                policy_code=seeded_policy.policy_code,
                title="Duplicate",
                category=PolicyCategory.REFUND,
                version=seeded_policy.version,
                effective_date=datetime.now(UTC),
                file_bytes=b"%PDF-1.4 content",
                original_filename="dup.pdf",
                mime_type="application/pdf",
                uploaded_by="admin",
            )

    def test_upload_success(self, db_session: Session):
        with patch("app.services.policy_service.Path.write_bytes"):
            with patch("app.services.policy_service.Path.mkdir"):
                service = PolicyService(session=db_session)
                result = service.upload(
                    policy_code="POL-NEW-001",
                    title="New Policy",
                    category=PolicyCategory.REFUND,
                    version="1.0",
                    effective_date=datetime.now(UTC),
                    file_bytes=b"%PDF-1.4 sample content",
                    original_filename="policy.pdf",
                    mime_type="application/pdf",
                    uploaded_by="admin",
                    description="Test policy",
                )

        assert result.policy_code == "POL-NEW-001"
        assert result.title == "New Policy"
        assert result.category == PolicyCategory.REFUND
        assert result.status == PolicyStatus.ACTIVE
        assert result.description == "Test policy"

    def test_list_all_empty(self, db_session: Session):
        service = PolicyService(session=db_session)
        result = service.list_all()
        assert result == []

    def test_get_metadata_not_found(self, db_session: Session):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.get_metadata(999)

    def test_update_metadata_not_found(self, db_session: Session):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.update_metadata(999, title="New Title")

    def test_activate_not_found(self, db_session: Session):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.activate(999)

    def test_archive_not_found(self, db_session: Session):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.archive(999)

    def test_delete_not_found(self, db_session: Session):
        service = PolicyService(session=db_session)
        with pytest.raises(ApplicationError):
            service.delete(999)

    def test_activate_archived_policy_raises(self, db_session: Session, seeded_policy):
        service = PolicyService(session=db_session)
        service.repository.set_status(seeded_policy, PolicyStatus.ARCHIVED)
        db_session.commit()

        with pytest.raises(ApplicationError):
            service.activate(seeded_policy.id)
