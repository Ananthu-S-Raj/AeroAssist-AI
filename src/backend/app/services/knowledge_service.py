from __future__ import annotations

import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ApplicationError
from app.core.logging import get_logger
from app.models.domain import PolicyChunk, PolicyDocument
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.policy_repository import PolicyRepository
from app.schemas.knowledge import PolicyChunkListResponse, PolicyChunkResponse
from app.services.base import BaseService

settings = get_settings()
logger = get_logger(__name__)


_SECTION_PATTERN = re.compile(
    r"^(?:(?:Section|Article|Clause|Policy|Rule)\s+[\d\.]+\s*[:\.]?\s*|"
    r"(?:CHAPTER|SECTION|ARTICLE)\s+[\dIVX]+[\s\-:]*|"
    r"^\d+\.\d+\s+)",
    re.IGNORECASE | re.MULTILINE,
)


class KnowledgeService(BaseService):
    service_name = "knowledge_service"

    def __init__(self, session: Session) -> None:
        self.session = session
        self.knowledge_repo = KnowledgeRepository(session)
        self.policy_repo = PolicyRepository(session)

    def ingest(self, policy_id: int) -> PolicyChunkListResponse:
        policy = self.policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )

        storage_path = Path(policy.storage_path)
        if not storage_path.exists():
            raise ApplicationError(
                message="Policy file not found on disk.",
                error_code="POLICY_FILE_MISSING",
            )

        started_at = time.time()
        logger.info(
            "policy_ingestion_started",
            extra={"policy_id": policy.id, "policy_code": policy.policy_code, "path": str(storage_path)},
        )

        pages = self._extract_pages(storage_path)
        page_count = len(pages)

        self.knowledge_repo.delete_all_by_policy(policy.id)
        chunks = self._chunk_pages(pages, policy.id)
        persisted = []
        for chunk in chunks:
            self.knowledge_repo.create(chunk)
            persisted.append(chunk)

        knowledge_base_status = "complete"
        chunk_count = len(persisted)
        last_indexed_at = datetime.now(timezone.utc)

        policy.knowledge_base_status = knowledge_base_status
        policy.chunk_count = chunk_count
        policy.last_indexed_at = last_indexed_at
        self.session.commit()

        for chunk in persisted:
            self.session.refresh(chunk)

        elapsed = time.time() - started_at
        logger.info(
            "policy_ingestion_complete",
            extra={
                "policy_id": policy.id,
                "pages": page_count,
                "chunks": chunk_count,
                "duration_seconds": round(elapsed, 3),
            },
        )

        items = [PolicyChunkResponse.model_validate(c) for c in persisted]
        return PolicyChunkListResponse(items=items, total=len(items))

    def list_chunks(self, policy_id: int) -> PolicyChunkListResponse:
        policy = self.policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )
        chunks = self.knowledge_repo.list_by_policy(policy.id)
        items = [PolicyChunkResponse.model_validate(c) for c in chunks]
        return PolicyChunkListResponse(items=items, total=len(items))

    def get_chunk(self, policy_id: int, chunk_id: int) -> PolicyChunkResponse:
        policy = self.policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )
        chunk = self.knowledge_repo.get_by_policy_and_id(chunk_id, policy.id)
        if chunk is None:
            raise ApplicationError(
                message="Chunk not found.",
                error_code="CHUNK_NOT_FOUND",
            )
        return PolicyChunkResponse.model_validate(chunk)

    def delete_chunks(self, policy_id: int) -> None:
        policy = self.policy_repo.get_by_id(policy_id)
        if policy is None:
            raise ApplicationError(
                message="Policy not found.",
                error_code="POLICY_NOT_FOUND",
            )
        self.knowledge_repo.delete_all_by_policy(policy.id)
        policy.knowledge_base_status = None
        policy.chunk_count = None
        policy.last_indexed_at = None
        self.session.commit()

    def _extract_pages(self, path: Path) -> list[tuple[int, str]]:
        reader = PdfReader(str(path))
        pages: list[tuple[int, str]] = []
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = self._normalize_text(text)
            pages.append((i, text))
        return pages

    def _normalize_text(self, text: str) -> str:
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
        text = text.strip()
        return text

    def _detect_section_title(self, text_block: str) -> str | None:
        lines = text_block.strip().split("\n")
        for line in lines[:3]:
            line = line.strip()
            if not line:
                continue
            if _SECTION_PATTERN.match(line) and len(line) < 200:
                return line
        return None

    def _chunk_pages(
        self,
        pages: list[tuple[int, str]],
        policy_document_id: int,
    ) -> list[PolicyChunk]:
        chunk_size = settings.chunk_size
        overlap = settings.chunk_overlap

        raw_chunks: list[tuple[int, str, int]] = []
        buffer = ""
        current_page = pages[0][0] if pages else 1

        for page_num, text in pages:
            current_page = page_num
            buffer += " " + text if buffer else text

            while len(buffer) >= chunk_size:
                split_at = self._find_split_point(buffer, chunk_size)
                segment = buffer[:split_at]
                raw_chunks.append((current_page, segment.strip(), len(segment)))
                buffer = buffer[split_at - overlap:] if (split_at - overlap) < len(buffer) else ""

        if buffer.strip():
            raw_chunks.append((current_page, buffer.strip(), len(buffer)))

        chunks: list[PolicyChunk] = []
        for i, (page_num, text, char_count) in enumerate(raw_chunks):
            section_title = self._detect_section_title(text)
            chunk_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
            token_estimate = max(1, char_count // 4)

            chunk = PolicyChunk(
                policy_document_id=policy_document_id,
                chunk_index=i,
                page_number=page_num,
                section_title=section_title,
                chunk_text=text,
                character_count=char_count,
                token_estimate=token_estimate,
                chunk_hash=chunk_hash,
            )
            chunks.append(chunk)

        return chunks

    def _find_split_point(self, text: str, target: int) -> int:
        if target >= len(text):
            return len(text)
        boundary = text.rfind("\n\n", 0, target)
        if boundary > target // 2:
            return boundary + 2
        boundary = text.rfind("\n", 0, target)
        if boundary > target // 2:
            return boundary + 1
        boundary = text.rfind(". ", 0, target)
        if boundary > target // 2:
            return boundary + 2
        return target
