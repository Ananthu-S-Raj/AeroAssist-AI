from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ApplicationError
from app.models.domain import PolicyDocument
from app.models.enums import PolicyCategory, PolicyStatus
from app.repositories.policy_repository import PolicyRepository
from app.schemas.policy import PolicyMetadata, PolicyUploadResponse
from app.services.base import BaseService

settings = get_settings()


class PolicyService(BaseService):
    service_name = "policy_service"

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = PolicyRepository(session)

    def upload(
        self,
        policy_code: str,
        title: str,
        category: PolicyCategory,
        version: str,
        effective_date: datetime,
        file_bytes: bytes,
        original_filename: str,
        mime_type: str,
        uploaded_by: str,
        description: str | None = None,
        notes: str | None = None,
    ) -> PolicyUploadResponse:
        if mime_type != "application/pdf":
            raise ApplicationError(
                message="Only PDF files are supported for policy uploads.",
                error_code="UNSUPPORTED_FILE_TYPE",
            )

        existing = self.repository.get_by_policy_code(policy_code)
        if existing and version == existing[0].version:
            raise ApplicationError(
                message=f"Version {version} of policy {policy_code} already exists.",
                error_code="POLICY_VERSION_EXISTS",
            )

        sha256_hash = hashlib.sha256(file_bytes).hexdigest()
        ext = Path(original_filename).suffix or ""
        stored_filename = f"{uuid.uuid4().hex}{ext}"

        policy_dir = settings.uploads_dir / "policies" / category.value / version
        policy_dir.mkdir(parents=True, exist_ok=True)
        storage_path = policy_dir / stored_filename
        storage_path.write_bytes(file_bytes)

        if existing:
            self.repository.deactivate_all_by_code(policy_code)

        now = datetime.now(timezone.utc)
        policy = PolicyDocument(
            policy_code=policy_code,
            title=title,
            category=category,
            version=version,
            description=description,
            effective_date=effective_date,
            uploaded_at=now,
            uploaded_by=uploaded_by,
            original_filename=original_filename,
            stored_filename=stored_filename,
            storage_path=str(storage_path),
            mime_type=mime_type,
            file_size=len(file_bytes),
            sha256_hash=sha256_hash,
            status=PolicyStatus.ACTIVE,
            notes=notes,
            created_by=uploaded_by,
            updated_by=uploaded_by,
        )
        self.repository.create(policy)
        self.session.commit()
        self.session.refresh(policy)

        return PolicyUploadResponse.model_validate(policy)

    def list_all(self) -> list[PolicyMetadata]:
        policies = self.repository.list_all()
        return [PolicyMetadata.model_validate(p) for p in policies]

    def get_metadata(self, policy_id: int) -> PolicyMetadata:
        policy = self.repository.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )
        return PolicyMetadata.model_validate(policy)

    def update_metadata(
        self,
        policy_id: int,
        title: str | None = None,
        description: str | None = None,
        category: str | None = None,
        notes: str | None = None,
    ) -> PolicyMetadata:
        policy = self.repository.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )

        resolved_category: PolicyCategory | None = None
        if category is not None:
            resolved_category = PolicyCategory(category)

        self.repository.update_metadata(
            policy,
            title=title,
            description=description,
            category=resolved_category,
            notes=notes,
        )
        policy.updated_by = "system"
        self.session.commit()
        self.session.refresh(policy)
        return PolicyMetadata.model_validate(policy)

    def activate(self, policy_id: int) -> PolicyMetadata:
        policy = self.repository.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )
        if policy.status == PolicyStatus.ARCHIVED:
            raise ApplicationError(
                message="Archived policies cannot be activated.",
                error_code="POLICY_ARCHIVED",
            )

        self.repository.deactivate_all_by_code(policy.policy_code)
        self.repository.set_status(policy, PolicyStatus.ACTIVE)
        policy.updated_by = "system"
        self.session.commit()
        self.session.refresh(policy)
        return PolicyMetadata.model_validate(policy)

    def archive(self, policy_id: int) -> PolicyMetadata:
        policy = self.repository.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )
        self.repository.set_status(policy, PolicyStatus.ARCHIVED)
        policy.updated_by = "system"
        self.session.commit()
        self.session.refresh(policy)
        return PolicyMetadata.model_validate(policy)

    def delete(self, policy_id: int) -> None:
        policy = self.repository.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )

        storage_path = Path(policy.storage_path)
        if storage_path.exists():
            storage_path.unlink()

        self.repository.delete(policy)
        self.session.commit()
