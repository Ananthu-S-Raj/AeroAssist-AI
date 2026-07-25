from __future__ import annotations

import os
import tempfile
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

_db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_db_file.close()
_db_path = _db_file.name

os.environ["DATABASE_URL"] = f"sqlite:///{_db_path}"
os.environ["OLLAMA_BASE_URL"] = "http://test:11434"
os.environ["OLLAMA_LLM_MODEL"] = "test-model"
os.environ["OLLAMA_EMBEDDING_MODEL"] = "test-embed-model"
os.environ["CHROMA_PERSIST_DIR"] = "/tmp/test_chroma"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["OPENAI_API_KEY"] = "test-key"
os.environ["LOG_LEVEL"] = "CRITICAL"

from app.core.config import get_settings
get_settings.cache_clear()

from app.database.database import Base, SessionLocal, engine
from app.models.domain import Booking, Passenger, PolicyDocument, PolicyChunk, RefundRequest, StatusHistory
from app.models.enums import (
    AIConfidence,
    DocumentType,
    EligibilityStatus,
    PolicyCategory,
    PolicyStatus,
    RefundStatus,
    UploadStatus,
    ValidationStatus,
)


@pytest.fixture(autouse=True)
def _test_settings():
    get_settings.cache_clear()
    yield


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    from app.main import app
    from app.core.dependencies import get_database_session

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_database_session] = override_get_db
    with patch("app.database.database.initialize_database"):
        with TestClient(app) as c:
            yield c
    app.dependency_overrides.clear()


@pytest.fixture
def mock_llm_provider() -> MagicMock:
    mock = MagicMock()
    mock._model = "test-model"
    mock.generate.return_value = (
        '{"eligibility": "eligible", "confidence": 85, "reasoning": "Test reasoning.", '
        '"policy_references": [], "missing_information": [], "next_action": "Process refund."}'
    )
    return mock


@pytest.fixture
def mock_embedding_provider() -> MagicMock:
    mock = MagicMock()
    mock.generate.return_value = [[0.1] * 4]
    mock.dimension.return_value = 4
    return mock


@pytest.fixture
def mock_vector_store() -> MagicMock:
    mock = MagicMock()
    mock.similarity_search.return_value = []
    mock.count.return_value = 0
    return mock


def make_passenger(**overrides) -> Passenger:
    defaults = dict(
        passenger_code="PAX-TEST-0001",
        full_name="Test Passenger",
        email="test@example.com",
        phone="+91-9876543000",
        data_classification="confidential",
        created_by="test",
        updated_by="test",
        actor_role="test",
    )
    defaults.update(overrides)
    return Passenger(**defaults)


def make_booking(passenger: Passenger, **overrides) -> Booking:
    now = datetime.now(UTC)
    defaults = dict(
        passenger=passenger,
        pnr="TEST12",
        ticket_number="9990000000000",
        route_origin="MAA",
        route_destination="LHR",
        cancellation_reason="Voluntary cancellation",
        original_ticket_fare=Decimal("42000.00"),
        base_fare=Decimal("34000.00"),
        airport_taxes=Decimal("4500.00"),
        fuel_surcharge=Decimal("1200.00"),
        convenience_fee=Decimal("300.00"),
        seat_selection_fee=Decimal("600.00"),
        meal_charges=Decimal("500.00"),
        baggage_charges=Decimal("700.00"),
        insurance_fee=Decimal("500.00"),
        processing_fee=Decimal("300.00"),
        booking_date=now - timedelta(days=45),
        departure_date=now + timedelta(days=45),
        cancellation_date=now - timedelta(days=10),
        currency="INR",
        booking_channel="Website",
        fare_class="Economy Flex",
        fare_type="Flexi Saver",
        airline="TestAir",
        ticket_status="Confirmed",
        created_by="test",
        updated_by="test",
        actor_role="test",
    )
    defaults.update(overrides)
    return Booking(**defaults)


def make_refund_request(passenger: Passenger, booking: Booking, **overrides) -> RefundRequest:
    defaults = dict(
        request_id="REQ-TEST-0001",
        passenger=passenger,
        booking=booking,
        status=RefundStatus.SUBMITTED,
        readiness_state=EligibilityStatus.INCOMPLETE,
        payment_method_status="missing",
        payment_method_value=None,
        comments="Test refund request",
        refund_reason="Change in travel plans",
        original_fare=Decimal("42000.00"),
        base_fare=Decimal("34000.00"),
        taxes=Decimal("4500.00"),
        penalty_amount=None,
        processing_fee=Decimal("300.00"),
        refundable_amount=None,
        non_refundable_amount=None,
        final_refund=None,
        policy_applied=None,
        ai_summary=None,
        confidence_score=None,
        policy_used=None,
        days_before_departure=None,
        calculation_timestamp=None,
        currency="INR",
        created_by="test",
        updated_by="test",
        actor_role="test",
    )
    defaults.update(overrides)
    return RefundRequest(**defaults)


def make_policy_document(**overrides) -> PolicyDocument:
    defaults = dict(
        policy_code="POL-TEST-001",
        title="Test Refund Policy",
        category=PolicyCategory.REFUND,
        version="1.0",
        description="Test policy for testing",
        effective_date=datetime.now(UTC),
        uploaded_at=datetime.now(UTC),
        uploaded_by="test",
        original_filename="test_policy.pdf",
        stored_filename="abc123.pdf",
        storage_path="/tmp/test_policy.pdf",
        mime_type="application/pdf",
        file_size=1024,
        sha256_hash="a" * 64,
        status=PolicyStatus.ACTIVE,
        notes=None,
        created_by="test",
        updated_by="test",
        actor_role="test",
    )
    defaults.update(overrides)
    return PolicyDocument(**defaults)


def make_policy_chunk(policy_document: PolicyDocument, **overrides) -> PolicyChunk:
    defaults = dict(
        policy_document=policy_document,
        chunk_index=0,
        page_number=1,
        section_title="Section 1",
        chunk_text="This is a test policy chunk for testing purposes.",
        character_count=58,
        token_estimate=15,
        chunk_hash="b" * 64,
    )
    defaults.update(overrides)
    return PolicyChunk(**defaults)


@pytest.fixture
def seeded_passenger(db_session: Session) -> Passenger:
    p = make_passenger()
    db_session.add(p)
    db_session.commit()
    db_session.refresh(p)
    return p


@pytest.fixture
def seeded_booking(db_session: Session, seeded_passenger: Passenger) -> Booking:
    b = make_booking(seeded_passenger)
    db_session.add(b)
    db_session.commit()
    db_session.refresh(b)
    return b


@pytest.fixture
def seeded_refund(db_session: Session, seeded_passenger: Passenger, seeded_booking: Booking) -> RefundRequest:
    r = make_refund_request(seeded_passenger, seeded_booking)
    db_session.add(r)
    db_session.commit()
    db_session.refresh(r)
    return r


@pytest.fixture
def seeded_policy(db_session: Session) -> PolicyDocument:
    p = make_policy_document()
    db_session.add(p)
    db_session.commit()
    db_session.refresh(p)
    return p


@pytest.fixture
def seeded_chunk(db_session: Session, seeded_policy: PolicyDocument) -> PolicyChunk:
    c = make_policy_chunk(seeded_policy)
    db_session.add(c)
    db_session.commit()
    db_session.refresh(c)
    return c


@pytest.fixture(autouse=True)
def _patch_ai_deps(mock_llm_provider: MagicMock, mock_embedding_provider: MagicMock, mock_vector_store: MagicMock) -> Generator[None, None, None]:
    with (
        patch("app.ai.llm.ollama_llm_provider.OllamaLLMProvider", return_value=mock_llm_provider),
        patch("app.services.eligibility_service.OllamaLLMProvider", return_value=mock_llm_provider),
        patch("app.api.v1.eligibility.OllamaLLMProvider", return_value=mock_llm_provider),
        patch("app.ai.providers.ollama_embedding_provider.OllamaEmbeddingProvider", return_value=mock_embedding_provider),
        patch("app.services.eligibility_service.OllamaEmbeddingProvider", return_value=mock_embedding_provider),
        patch("app.api.v1.retrieval.OllamaEmbeddingProvider", return_value=mock_embedding_provider),
        patch("app.api.v1.embeddings.OllamaEmbeddingProvider", return_value=mock_embedding_provider),
        patch("app.ai.vectorstores.chroma_vector_store.ChromaVectorStore", return_value=mock_vector_store),
        patch("app.services.eligibility_service.ChromaVectorStore", return_value=mock_vector_store),
        patch("app.api.v1.retrieval.ChromaVectorStore", return_value=mock_vector_store),
        patch("app.api.v1.embeddings.ChromaVectorStore", return_value=mock_vector_store),
    ):
        yield


def pytest_unconfigure() -> None:
    engine.dispose()
    if os.path.exists(_db_path):
        os.unlink(_db_path)
