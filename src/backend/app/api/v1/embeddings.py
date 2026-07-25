from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.ai.embeddings.embedding_service import EmbeddingService
from app.ai.pipelines.embedding_pipeline import EmbeddingPipeline
from app.ai.providers.ollama_embedding_provider import OllamaEmbeddingProvider
from app.ai.vectorstores.chroma_vector_store import ChromaVectorStore
from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.policy_repository import PolicyRepository
from app.schemas.embedding import EmbeddingStatusResponse

router = APIRouter(prefix="/policies/{policy_id}/embeddings", tags=["Embeddings"])


def _build_service(session: Session) -> EmbeddingService:
    return EmbeddingService(
        embedding_provider=OllamaEmbeddingProvider(),
        vector_store=ChromaVectorStore(),
        policy_repo=PolicyRepository(session),
        knowledge_repo=KnowledgeRepository(session),
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def generate_embeddings(
    policy_id: int,
    session: Session = Depends(get_database_session),
):
    service = _build_service(session)
    pipeline = EmbeddingPipeline(service)
    count = pipeline.run(policy_id)
    return build_success_response(
        data={"policy_id": policy_id, "vectors_generated": count},
        message="Embeddings generated successfully.",
    )


@router.delete("", status_code=status.HTTP_200_OK)
def delete_embeddings(
    policy_id: int,
    session: Session = Depends(get_database_session),
):
    service = _build_service(session)
    service.delete_embeddings(policy_id)
    return build_success_response(message="Embeddings deleted successfully.")


@router.get("/status")
def embedding_status(
    policy_id: int,
    session: Session = Depends(get_database_session),
):
    service = _build_service(session)
    status_data = service.get_status(policy_id)
    return build_success_response(data=status_data, message="Embedding status retrieved successfully.")
