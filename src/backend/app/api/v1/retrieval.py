from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.providers.ollama_embedding_provider import OllamaEmbeddingProvider
from app.ai.vectorstores.chroma_vector_store import ChromaVectorStore
from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.schemas.retrieval import SearchRequest
from app.services.retrieval_service import RetrievalService

router = APIRouter(prefix="/retrieval", tags=["Retrieval"])


def _build_service(session: Session) -> RetrievalService:
    return RetrievalService(
        session=session,
        embedding_provider=OllamaEmbeddingProvider(),
        vector_store=ChromaVectorStore(),
    )


@router.post("/search")
def search_policies(
    payload: SearchRequest,
    session: Session = Depends(get_database_session),
):
    service = _build_service(session)
    result = service.search(
        refund_request_id=payload.refund_request_id,
        top_k=payload.top_k,
    )
    return build_success_response(
        data=result.model_dump(),
        message="Search completed successfully.",
    )
