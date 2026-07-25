from __future__ import annotations

from pydantic import BaseModel, Field


class PolicyReference(BaseModel):
    policy_code: str
    policy_title: str
    section: str
    rule_summary: str
    chunk_id: int | None = None
    similarity_score: float | None = None
    page: int | None = None
    version: str | None = None


class ProcessingMetadata(BaseModel):
    model: str = Field(..., description="LLM model used for assessment")
    embedding_model: str = Field(..., description="Embedding model used for retrieval")
    prompt_version: str = Field(..., description="Version of the prompt template")
    retrieval_top_k: int = Field(..., description="Number of policy chunks retrieved")
    retrieved_chunks: int = Field(..., description="Number of chunks actually returned")
    processing_time_ms: float = Field(..., description="Total processing time in milliseconds")


class EligibilityRequest(BaseModel):
    refund_request_id: int = Field(..., description="ID of the refund request to assess")
    top_k: int = Field(default=5, ge=1, le=50, description="Number of policy chunks to retrieve")


class EligibilityResponse(BaseModel):
    eligibility: str
    confidence: int
    reasoning: str
    reasonings: list[str] = Field(default_factory=list)
    policy_references: list[PolicyReference]
    missing_information: list[str]
    next_action: str
    ai_mode: str
    processing_metadata: ProcessingMetadata | None = None
