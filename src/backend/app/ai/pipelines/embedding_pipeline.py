from __future__ import annotations

import time

from app.ai.embeddings.embedding_service import EmbeddingService
from app.core.logging import get_logger

logger = get_logger(__name__)


class EmbeddingPipeline:
    def __init__(self, embedding_service: EmbeddingService) -> None:
        self._embedding_service = embedding_service

    def run(self, policy_id: int) -> int:
        started_at = time.time()
        logger.info("embedding_pipeline_started", extra={"policy_id": policy_id})
        count = self._embedding_service.embed_policy(policy_id)
        elapsed = time.time() - started_at
        logger.info(
            "embedding_pipeline_complete",
            extra={"policy_id": policy_id, "vectors": count, "duration_seconds": round(elapsed, 3)},
        )
        return count
