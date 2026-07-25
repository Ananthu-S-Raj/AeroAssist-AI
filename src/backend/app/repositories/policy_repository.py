from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.orm import joinedload

from app.models.domain import PolicyDocument
from app.models.enums import PolicyStatus
from app.repositories.base import BaseRepository


class PolicyRepository(BaseRepository[PolicyDocument]):
    def list_all(self) -> list[PolicyDocument]:
        statement = select(PolicyDocument).order_by(PolicyDocument.uploaded_at.desc())
        return list(self.session.scalars(statement).all())

    def get_by_id(self, policy_id: int) -> PolicyDocument | None:
        statement = select(PolicyDocument).where(PolicyDocument.id == policy_id)
        return self.session.scalar(statement)

    def get_by_policy_code(self, policy_code: str) -> list[PolicyDocument]:
        statement = (
            select(PolicyDocument)
            .where(PolicyDocument.policy_code == policy_code)
            .order_by(PolicyDocument.uploaded_at.desc())
        )
        return list(self.session.scalars(statement).all())

    def get_active_by_policy_code(self, policy_code: str) -> PolicyDocument | None:
        statement = select(PolicyDocument).where(
            PolicyDocument.policy_code == policy_code,
            PolicyDocument.status == PolicyStatus.ACTIVE,
        )
        return self.session.scalar(statement)

    def create(self, policy: PolicyDocument) -> PolicyDocument:
        return self.add(policy)

    def update_metadata(
        self,
        policy: PolicyDocument,
        title: str | None = None,
        description: str | None = None,
        category: str | None = None,
        notes: str | None = None,
    ) -> PolicyDocument:
        if title is not None:
            policy.title = title
        if description is not None:
            policy.description = description
        if category is not None:
            policy.category = category
        if notes is not None:
            policy.notes = notes
        return policy

    def set_status(self, policy: PolicyDocument, status: PolicyStatus) -> PolicyDocument:
        policy.status = status
        return policy

    def deactivate_all_by_code(self, policy_code: str) -> None:
        stmt = (
            update(PolicyDocument)
            .where(
                PolicyDocument.policy_code == policy_code,
                PolicyDocument.status == PolicyStatus.ACTIVE,
            )
            .values(status=PolicyStatus.INACTIVE)
        )
        self.session.execute(stmt)
        self.session.flush()

    def delete(self, policy: PolicyDocument) -> None:
        self.session.delete(policy)
        self.session.flush()
