from __future__ import annotations

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.ai.vectorstores.vector_store import VectorDocument, VectorStore
from app.core.config import get_settings

settings = get_settings()


class ChromaVectorStore(VectorStore):
    def __init__(self) -> None:
        client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = client.get_or_create_collection(
            name=settings.chroma_collection_name,
        )

    def add(self, documents: list[VectorDocument]) -> None:
        ids = [d.id for d in documents]
        embeddings = [d.vector for d in documents]
        metadatas = [d.metadata for d in documents]
        self._collection.add(ids=ids, embeddings=embeddings, metadatas=metadatas)

    def delete_by_filter(self, key: str, value: object) -> None:
        self._collection.delete(where={key: value})

    def count(self) -> int:
        return self._collection.count()

    def similarity_search(
        self, vector: list[float], top_k: int = 5
    ) -> list[tuple[VectorDocument, float]]:
        results = self._collection.query(
            query_embeddings=[vector],
            n_results=top_k,
            include=["metadatas", "distances"],
        )
        if not results["ids"] or not results["ids"][0]:
            return []

        docs: list[tuple[VectorDocument, float]] = []
        for idx, doc_id in enumerate(results["ids"][0]):
            metadata = results["metadatas"][0][idx] if results["metadatas"] else {}
            distance = results["distances"][0][idx] if results["distances"] else 0.0
            similarity = 1.0 - distance
            doc = VectorDocument(
                id=doc_id,
                vector=[],
                metadata={k: v for k, v in metadata.items()} if metadata else {},
            )
            docs.append((doc, round(similarity, 4)))
        return docs
