from typing import Generic, TypeVar

from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    """Base repository abstraction for SQLAlchemy-backed repositories."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, instance: ModelType) -> ModelType:
        self.session.add(instance)
        self.session.flush()
        return instance

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()

    def refresh(self, instance: ModelType) -> ModelType:
        self.session.refresh(instance)
        return instance
