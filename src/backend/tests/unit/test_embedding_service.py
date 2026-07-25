from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from app.ai.embeddings.embedding_service import EmbeddingService
from app.core.exceptions import ApplicationError


class TestEmbeddingService:
    def test_embed_policy_not_found(self, db_session: Session):
        service = EmbeddingService(
            embedding_provider=MagicMock(),
            vector_store=MagicMock(),
            policy_repo=MagicMock(),
            knowledge_repo=MagicMock(),
        )
        service._policy_repo.get_by_id.return_value = None

        with pytest.raises(ApplicationError):
            service.embed_policy(999)

    def test_embed_policy_no_chunks(self, db_session: Session, seeded_policy):
        service = EmbeddingService(
            embedding_provider=MagicMock(),
            vector_store=MagicMock(),
            policy_repo=MagicMock(),
            knowledge_repo=MagicMock(),
        )
        service._policy_repo.get_by_id.return_value = seeded_policy
        service._knowledge_repo.list_by_policy.return_value = []

        with pytest.raises(ApplicationError):
            service.embed_policy(seeded_policy.id)

    def test_embed_policy_success(self, db_session: Session, seeded_policy, seeded_chunk):
        mock_embed = MagicMock()
        mock_embed.generate.return_value = [[0.1, 0.2, 0.3, 0.4]]

        mock_store = MagicMock()

        service = EmbeddingService(
            embedding_provider=mock_embed,
            vector_store=mock_store,
            policy_repo=MagicMock(),
            knowledge_repo=MagicMock(),
        )
        service._policy_repo.get_by_id.return_value = seeded_policy
        service._knowledge_repo.list_by_policy.return_value = [seeded_chunk]
        service._policy_repo.session = db_session

        count = service.embed_policy(seeded_policy.id)

        assert count == 1
        mock_store.add.assert_called_once()
        mock_store.delete_by_filter.assert_called_once_with("policy_id", seeded_policy.id)

    def test_delete_embeddings_not_found(self, db_session: Session):
        service = EmbeddingService(
            embedding_provider=MagicMock(),
            vector_store=MagicMock(),
            policy_repo=MagicMock(),
            knowledge_repo=MagicMock(),
        )
        service._policy_repo.get_by_id.return_value = None

        with pytest.raises(ApplicationError):
            service.delete_embeddings(999)

    def test_get_status_not_found(self, db_session: Session):
        service = EmbeddingService(
            embedding_provider=MagicMock(),
            vector_store=MagicMock(),
            policy_repo=MagicMock(),
            knowledge_repo=MagicMock(),
        )
        service._policy_repo.get_by_id.return_value = None

        with pytest.raises(ApplicationError):
            service.get_status(999)

    def test_get_status_success(self, seeded_policy):
        service = EmbeddingService(
            embedding_provider=MagicMock(),
            vector_store=MagicMock(),
            policy_repo=MagicMock(),
            knowledge_repo=MagicMock(),
        )
        service._policy_repo.get_by_id.return_value = seeded_policy

        status = service.get_status(seeded_policy.id)
        assert status["policy_id"] == seeded_policy.id
