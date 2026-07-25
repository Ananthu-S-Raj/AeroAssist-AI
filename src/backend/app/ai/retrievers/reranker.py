from __future__ import annotations

from abc import ABC, abstractmethod


class Reranker(ABC):
    @abstractmethod
    def rerank(
        self,
        results: list[tuple[float, str, list[float], dict]],
        top_k: int,
    ) -> list[tuple[float, str, list[float], dict]]:
        ...


class SimilarityReranker(Reranker):
    def rerank(
        self,
        results: list[tuple[float, str, list[float], dict]],
        top_k: int,
    ) -> list[tuple[float, str, list[float], dict]]:
        seen: set[str] = set()
        deduped: list[tuple[float, str, list[float], dict]] = []

        for score, chunk_id_str, vector, metadata in results:
            if chunk_id_str not in seen:
                seen.add(chunk_id_str)
                deduped.append((score, chunk_id_str, vector, metadata))

        deduped.sort(key=lambda x: x[0], reverse=True)
        return deduped[:top_k]
