from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import ApplicationError
from app.services.retrieval_service import RetrievalService


class TestRetrievalService:
    def test_search_refund_not_found(self, db_session: Session, mock_embedding_provider: MagicMock, mock_vector_store: MagicMock):
        service = RetrievalService(
            session=db_session,
            embedding_provider=mock_embedding_provider,
            vector_store=mock_vector_store,
        )
        with pytest.raises(ApplicationError):
            service.search(refund_request_id=999, top_k=5)

    def test_search_empty_results(self, db_session: Session, seeded_refund, mock_embedding_provider: MagicMock, mock_vector_store: MagicMock):
        service = RetrievalService(
            session=db_session,
            embedding_provider=mock_embedding_provider,
            vector_store=mock_vector_store,
        )
        mock_vector_store.similarity_search.return_value = []
        result = service.search(refund_request_id=seeded_refund.id, top_k=5)
        assert result.total_results == 0
        assert result.results == []
        assert result.refund_request_id == seeded_refund.id

    def test_search_with_reranked_results(self, db_session: Session, seeded_refund, seeded_policy, seeded_chunk, mock_embedding_provider: MagicMock, mock_vector_store: MagicMock):
        from app.ai.vectorstores.vector_store import VectorDocument

        mock_vector_store.similarity_search.return_value = [
            (VectorDocument(id=f"chunk_{seeded_chunk.id}", vector=[0.1, 0.2, 0.3, 0.4], metadata={"policy_id": seeded_policy.id, "chunk_id": seeded_chunk.id, "chunk_index": 0, "page_number": 1, "section_title": "Section 1", "chunk_hash": "abc"}), 0.95),
        ]

        service = RetrievalService(
            session=db_session,
            embedding_provider=mock_embedding_provider,
            vector_store=mock_vector_store,
        )

        result = service.search(refund_request_id=seeded_refund.id, top_k=5)
        assert result.total_results == 1
        assert result.results[0].policy_code == seeded_policy.policy_code
        assert result.results[0].chunk_text == seeded_chunk.chunk_text

    def test_builds_queries_from_refund(self, db_session: Session, seeded_refund, mock_embedding_provider: MagicMock, mock_vector_store: MagicMock):
        service = RetrievalService(
            session=db_session,
            embedding_provider=mock_embedding_provider,
            vector_store=mock_vector_store,
        )
        queries = service._query_strategy.build(seeded_refund)
        assert len(queries) == 3
        assert all(isinstance(q, str) for q in queries)
        assert seeded_refund.booking.pnr in queries[0]
