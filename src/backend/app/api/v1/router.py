from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.code_review import router as code_review_router
from app.api.v1.documents import router as documents_router
from app.api.v1.eligibility import router as eligibility_router
from app.api.v1.embeddings import router as embeddings_router
from app.api.v1.health import router as health_router
from app.api.v1.knowledge import router as knowledge_router
from app.api.v1.policies import router as policies_router
from app.api.v1.refunds import router as refunds_router
from app.api.v1.retrieval import router as retrieval_router
from app.api.v1.version import router as version_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(version_router)
api_v1_router.include_router(refunds_router)
api_v1_router.include_router(documents_router)
api_v1_router.include_router(eligibility_router)
api_v1_router.include_router(embeddings_router)
api_v1_router.include_router(policies_router)
api_v1_router.include_router(knowledge_router)
api_v1_router.include_router(code_review_router)
api_v1_router.include_router(admin_router)
api_v1_router.include_router(retrieval_router)
