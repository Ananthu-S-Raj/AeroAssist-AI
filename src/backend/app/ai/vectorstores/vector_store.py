from __future__ import annotations

from abc import ABC, abstractmethod


class VectorDocument:
    def __init__(
        self,
        id: str,
        vector: list[float],
        metadata: dict[str, object],
    ) -> None:
        self.id = id
        self.vector = vector
        self.metadata = metadata


class VectorStore(ABC):
    @abstractmethod
    def add(self, documents: list[VectorDocument]) -> None:
        ...

    @abstractmethod
    def delete_by_filter(self, key: str, value: object) -> None:
        ...

    @abstractmethod
    def count(self) -> int:
        ...

    @abstractmethod
    def similarity_search(
        self, vector: list[float], top_k: int = 5
    ) -> list[tuple[VectorDocument, float]]:
        ...
