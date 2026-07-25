from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.database import get_db_session


def get_app_settings():
    """Provide application settings dependency."""
    return get_settings()


def get_database_session() -> Generator[Session, None, None]:
    """Provide SQLAlchemy database session dependency."""
    yield from get_db_session()
