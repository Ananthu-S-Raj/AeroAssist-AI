from __future__ import annotations

from sqlalchemy import delete, select

from app.models.domain import PolicyChunk
from app.repositories.base import BaseRepository


class KnowledgeRepository(BaseRepository[PolicyChunk]):
    def list_by_policy(self, policy_document_id: int) -> list[PolicyChunk]:
        statement = (
            select(PolicyChunk)
            .where(PolicyChunk.policy_document_id == policy_document_id)
            .order_by(PolicyChunk.chunk_index)
        )
        return list(self.session.scalars(statement).all())

    def get_by_id(self, chunk_id: int) -> PolicyChunk | None:
        statement = select(PolicyChunk).where(PolicyChunk.id == chunk_id)
        return self.session.scalar(statement)

    def get_by_policy_and_id(self, chunk_id: int, policy_document_id: int) -> PolicyChunk | None:
        statement = select(PolicyChunk).where(
            PolicyChunk.id == chunk_id,
            PolicyChunk.policy_document_id == policy_document_id,
        )
        return self.session.scalar(statement)

    def create(self, chunk: PolicyChunk) -> PolicyChunk:
        return self.add(chunk)

    def delete_all_by_policy(self, policy_document_id: int) -> None:
        stmt = delete(PolicyChunk).where(PolicyChunk.policy_document_id == policy_document_id)
        self.session.execute(stmt)
        self.session.flush()
