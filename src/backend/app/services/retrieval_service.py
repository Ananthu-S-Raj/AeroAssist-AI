from __future__ import annotations

from sqlalchemy.orm import Session

from app.ai.providers.embedding_provider import EmbeddingProvider
from app.ai.retrievers.query_strategy import QueryStrategy, SemanticQueryStrategy
from app.ai.retrievers.reranker import Reranker, SimilarityReranker
from app.ai.vectorstores.vector_store import VectorStore
from app.core.exceptions import ApplicationError
from app.core.logging import get_logger
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.policy_repository import PolicyRepository
from app.repositories.refund_repository import RefundRepository
from app.schemas.retrieval import SearchChunkResult, SearchResponse

logger = get_logger(__name__)


class RetrievalService:
    def __init__(
        self,
        session: Session,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
        query_strategy: QueryStrategy | None = None,
        reranker: Reranker | None = None,
    ) -> None:
        self._session = session
        self._embedding_provider = embedding_provider
        self._vector_store = vector_store
        self._query_strategy = query_strategy or SemanticQueryStrategy()
        self._reranker = reranker or SimilarityReranker()
        self._refund_repo = RefundRepository(session)
        self._policy_repo = PolicyRepository(session)

    def search(self, refund_request_id: int, top_k: int = 5) -> SearchResponse:
        refund = self._refund_repo.get_by_id(refund_request_id)
        if refund is None:
            raise ApplicationError(
                message="Refund request not found.",
                error_code="REFUND_NOT_FOUND",
            )

        queries = self._query_strategy.build(refund)

        logger.info(
            "retrieval_search_started",
            extra={"refund_request_id": refund_request_id, "queries": len(queries)},
        )

        all_results: list[tuple[float, str, list[float], dict]] = []

        for query_text in queries:
            vectors = self._embedding_provider.generate([query_text])
            query_vector = vectors[0]
            results = self._vector_store.similarity_search(query_vector, top_k=top_k)

            for doc, score in results:
                chunk_id_str = doc.id
                all_results.append((score, chunk_id_str, query_vector, doc.metadata))

        top_results = self._reranker.rerank(all_results, top_k=top_k)

        enriched: list[SearchChunkResult] = []
        for score, chunk_id_str, _, metadata in top_results:
            chunk_id = int(chunk_id_str.replace("chunk_", ""))
            policy_id = int(metadata.get("policy_id", 0))

            policy = self._policy_repo.get_by_id(policy_id)
            policy_code = policy.policy_code if policy else "unknown"
            policy_title = policy.title if policy else "Unknown Policy"
            policy_version = policy.version if policy else "0.0"
            policy_category = policy.category.value if policy and hasattr(policy, "category") else "unknown"

            knowledge_repo = KnowledgeRepository(self._session)
            chunk = knowledge_repo.get_by_id(chunk_id)

            if chunk is None:
                continue

            enriched.append(
                SearchChunkResult(
                    chunk_id=chunk.id,
                    chunk_index=chunk.chunk_index,
                    page_number=chunk.page_number,
                    section_title=chunk.section_title,
                    chunk_text=chunk.chunk_text,
                    similarity_score=score,
                    policy_id=policy_id,
                    policy_code=policy_code,
                    policy_title=policy_title,
                    policy_version=policy_version,
                    policy_category=policy_category,
                )
            )

        logger.info(
            "retrieval_search_complete",
            extra={
                "refund_request_id": refund_request_id,
                "total_candidates": len(all_results),
                "returned": len(enriched),
            },
        )

        return SearchResponse(
            query=queries[0],
            refund_request_id=refund_request_id,
            top_k=top_k,
            results=enriched,
            total_results=len(enriched),
        )
