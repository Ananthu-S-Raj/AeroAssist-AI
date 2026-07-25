from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.models.domain import Document
from app.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    def list_by_refund(self, refund_request_id: int) -> list[Document]:
        statement = (
            select(Document)
            .where(Document.refund_request_id == refund_request_id)
            .order_by(Document.uploaded_at.desc())
        )
        return list(self.session.scalars(statement).all())

    def get_by_id(self, document_id: int) -> Document | None:
        statement = select(Document).where(Document.id == document_id)
        return self.session.scalar(statement)

    def get_by_refund_and_id(self, document_id: int, refund_request_id: int) -> Document | None:
        statement = select(Document).where(
            Document.id == document_id,
            Document.refund_request_id == refund_request_id,
        )
        return self.session.scalar(statement)

    def create(self, document: Document) -> Document:
        return self.add(document)

    def delete(self, document: Document) -> None:
        self.session.delete(document)
        self.session.flush()
