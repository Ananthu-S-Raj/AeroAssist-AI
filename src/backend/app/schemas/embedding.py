from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class EmbeddingStatusResponse(BaseModel):
    policy_id: int
    embedding_status: str | None
    vector_count: int
    last_embedded_at: datetime | None = None
