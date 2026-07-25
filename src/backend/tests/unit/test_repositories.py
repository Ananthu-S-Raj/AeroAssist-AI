import pytest
from sqlalchemy.orm import Session

from app.models.domain import PolicyChunk
from app.repositories.document_repository import DocumentRepository
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.policy_repository import PolicyRepository
from app.repositories.refund_repository import RefundRepository


class TestRefundRepository:
    def test_list_all(self, db_session: Session, seeded_refund):
        repo = RefundRepository(db_session)
        results = repo.list_all()
        assert len(results) == 1
        assert results[0].id == seeded_refund.id

    def test_create(self, db_session: Session, seeded_passenger, seeded_booking):
        repo = RefundRepository(db_session)
        refund = repo.create(seeded_passenger, seeded_booking, "VISA", "test", "agent1")
        assert refund.request_id is not None
        assert refund.status.value == "Submitted"

    def test_add_eligibility_assessment(self, db_session: Session, seeded_refund):
        from datetime import UTC, datetime
        from app.models.enums import AIConfidence, EligibilityStatus

        repo = RefundRepository(db_session)
        repo.add_eligibility_assessment(
            refund=seeded_refund,
            assessment_outcome=EligibilityStatus.ADVISORY_ELIGIBLE,
            rationale_summary="Test assessment",
            confidence_level=AIConfidence.HIGH,
            assessed_at=datetime.now(UTC),
            updated_by="test",
        )
        db_session.commit()
        db_session.refresh(seeded_refund)
        assert len(seeded_refund.eligibility_assessments) == 1

    def test_add_audit_log(self, db_session: Session, seeded_refund):
        repo = RefundRepository(db_session)
        repo.add_audit_log(seeded_refund, "test_event", '{"key": "value"}', "test_user")
        db_session.commit()
        db_session.refresh(seeded_refund)
        assert len(seeded_refund.audit_logs) == 1


class TestPolicyRepository:
    def test_get_by_policy_code(self, db_session: Session, seeded_policy):
        repo = PolicyRepository(db_session)
        results = repo.get_by_policy_code(seeded_policy.policy_code)
        assert len(results) == 1

    def test_list_all(self, db_session: Session, seeded_policy):
        repo = PolicyRepository(db_session)
        results = repo.list_all()
        assert len(results) == 1

    def test_set_status(self, db_session: Session, seeded_policy):
        from app.models.enums import PolicyStatus
        repo = PolicyRepository(db_session)
        repo.set_status(seeded_policy, PolicyStatus.INACTIVE)
        db_session.commit()
        db_session.refresh(seeded_policy)
        assert seeded_policy.status == PolicyStatus.INACTIVE


class TestKnowledgeRepository:
    def test_list_by_policy(self, db_session: Session, seeded_policy, seeded_chunk):
        repo = KnowledgeRepository(db_session)
        results = repo.list_by_policy(seeded_policy.id)
        assert len(results) == 1

    def test_get_by_id(self, db_session: Session, seeded_policy, seeded_chunk):
        repo = KnowledgeRepository(db_session)
        chunk = repo.get_by_id(seeded_chunk.id)
        assert chunk is not None
        assert chunk.id == seeded_chunk.id

    def test_delete_all_by_policy(self, db_session: Session, seeded_policy, seeded_chunk):
        repo = KnowledgeRepository(db_session)
        repo.delete_all_by_policy(seeded_policy.id)
        db_session.commit()
        remaining = repo.list_by_policy(seeded_policy.id)
        assert len(remaining) == 0


class TestDocumentRepository:
    def test_list_by_refund(self, db_session: Session):
        repo = DocumentRepository(db_session)
        results = repo.list_by_refund(999)
        assert results == []
