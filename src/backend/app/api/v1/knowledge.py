from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.schemas.knowledge import PolicyChunkListResponse, PolicyChunkResponse
from app.services.knowledge_service import KnowledgeService

router = APIRouter(prefix="/policies/{policy_id}/chunks", tags=["Knowledge Base"])


def get_knowledge_service(session: Session = Depends(get_database_session)) -> KnowledgeService:
    return KnowledgeService(session=session)


@router.post("/ingest", status_code=status.HTTP_201_CREATED)
def ingest_policy(
    policy_id: int,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    result = service.ingest(policy_id)
    return build_success_response(data=result.model_dump(), message="Policy ingested successfully.")


@router.get("")
def list_chunks(
    policy_id: int,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    result = service.list_chunks(policy_id)
    return build_success_response(data=result.model_dump(), message="Chunks retrieved successfully.")


@router.get("/{chunk_id}")
def get_chunk(
    policy_id: int,
    chunk_id: int,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    chunk = service.get_chunk(policy_id, chunk_id)
    return build_success_response(data=chunk.model_dump(), message="Chunk retrieved successfully.")


@router.delete("", status_code=status.HTTP_200_OK)
def delete_chunks(
    policy_id: int,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    service.delete_chunks(policy_id)
    return build_success_response(message="Chunks deleted successfully.")
