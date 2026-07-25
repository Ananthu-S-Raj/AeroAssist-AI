from __future__ import annotations

from app.ai.providers.embedding_provider import EmbeddingProvider
from app.ai.vectorstores.vector_store import VectorDocument, VectorStore
from app.core.exceptions import ApplicationError
from app.core.logging import get_logger
from app.models.domain import PolicyChunk
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.policy_repository import PolicyRepository

logger = get_logger(__name__)


class EmbeddingService:
    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
        policy_repo: PolicyRepository,
        knowledge_repo: KnowledgeRepository,
    ) -> None:
        self._embedding_provider = embedding_provider
        self._vector_store = vector_store
        self._policy_repo = policy_repo
        self._knowledge_repo = knowledge_repo

    def embed_policy(self, policy_id: int) -> int:
        policy = self._policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(message="Policy not found.", error_code="POLICY_NOT_FOUND")

        chunks = self._knowledge_repo.list_by_policy(policy_id)
        if not chunks:
            raise ApplicationError(
                message="No chunks found. Ingest the policy first.",
                error_code="NO_CHUNKS",
            )

        texts = [c.chunk_text for c in chunks]
        vectors = self._embedding_provider.generate(texts)

        docs = []
        for chunk, vector in zip(chunks, vectors):
            doc = VectorDocument(
                id=f"chunk_{chunk.id}",
                vector=vector,
                metadata={
                    "chunk_id": chunk.id,
                    "policy_id": policy.id,
                    "chunk_index": chunk.chunk_index,
                    "page_number": chunk.page_number or 0,
                    "section_title": chunk.section_title or "",
                    "chunk_hash": chunk.chunk_hash,
                },
            )
            docs.append(doc)

        self._vector_store.delete_by_filter("policy_id", policy.id)
        self._vector_store.add(docs)

        from datetime import datetime, timezone

        policy.embedding_status = "complete"
        policy.last_embedded_at = datetime.now(timezone.utc)
        self._policy_repo.session.commit()

        logger.info(
            "embeddings_generated",
            extra={"policy_id": policy.id, "chunks": len(chunks), "vectors": len(docs)},
        )
        return len(docs)

    def delete_embeddings(self, policy_id: int) -> None:
        policy = self._policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(message="Policy not found.", error_code="POLICY_NOT_FOUND")

        self._vector_store.delete_by_filter("policy_id", policy.id)
        policy.embedding_status = None
        policy.last_embedded_at = None
        self._policy_repo.session.commit()

        logger.info("embeddings_deleted", extra={"policy_id": policy.id})

    def get_status(self, policy_id: int) -> dict:
        policy = self._policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(message="Policy not found.", error_code="POLICY_NOT_FOUND")
        return {
            "policy_id": policy.id,
            "embedding_status": policy.embedding_status,
            "vector_count": self._vector_store.count(),
            "last_embedded_at": policy.last_embedded_at,
        }
