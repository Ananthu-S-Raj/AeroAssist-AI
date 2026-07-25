from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, close_all_sessions, sessionmaker

from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class Base(DeclarativeBase):
    """Base SQLAlchemy declarative class."""


def _create_engine():
    return create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
        future=True,
        pool_pre_ping=True,
    )


engine = _create_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, class_=Session)


def _sqlite_database_path(database_url: str) -> Path | None:
    if not database_url.startswith("sqlite:///"):
        return None
    relative_path = database_url.removeprefix("sqlite:///")
    return Path(relative_path)


def _collect_missing_columns(table_name: str, expected_columns: set[str]) -> list[str]:
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    if table_name not in existing_tables:
        return []
    actual_columns = {column["name"] for column in inspector.get_columns(table_name)}
    return sorted(expected_columns - actual_columns)


def _is_sqlite_schema_stale() -> tuple[bool, dict[str, list[str]]]:
    database_path = _sqlite_database_path(settings.database_url)
    if database_path is None or not database_path.exists():
        return False, {}

    missing_by_table = {
        "bookings": _collect_missing_columns(
            "bookings",
            {
                "original_ticket_fare",
                "base_fare",
                "airport_taxes",
                "fuel_surcharge",
                "convenience_fee",
                "seat_selection_fee",
                "meal_charges",
                "baggage_charges",
                "insurance_fee",
                "processing_fee",
                "booking_date",
                "departure_date",
                "cancellation_date",
                "currency",
                "booking_channel",
                "fare_class",
                "fare_type",
                "airline",
                "ticket_status",
                "refund_status",
                "payment_method",
            },
        ),
        "refund_requests": _collect_missing_columns(
            "refund_requests",
            {
                "original_fare",
                "base_fare",
                "taxes",
                "penalty_amount",
                "processing_fee",
                "refundable_amount",
                "non_refundable_amount",
                "final_refund",
                "policy_applied",
                "ai_summary",
                "confidence_score",
                "policy_used",
                "days_before_departure",
                "calculation_timestamp",
                "currency",
            },
        ),
    }
    missing_by_table = {table: columns for table, columns in missing_by_table.items() if columns}
    return bool(missing_by_table), missing_by_table


def _dispose_database_resources() -> None:
    close_all_sessions()
    engine.dispose()


def _recreate_engine_and_sessionmaker() -> None:
    global engine, SessionLocal
    engine = _create_engine()
    SessionLocal.configure(bind=engine)


def _reset_sqlite_database_if_schema_stale() -> bool:
    database_path = _sqlite_database_path(settings.database_url)
    is_stale, missing_by_table = _is_sqlite_schema_stale()
    if database_path is None or not is_stale:
        return False

    logger.warning(
        "database_schema_stale_resetting_sqlite",
        extra={
            "database_url": settings.database_url,
            "database_path": str(database_path),
            "missing_columns": missing_by_table,
        },
    )

    try:
        _dispose_database_resources()
        database_path.unlink(missing_ok=True)
        _recreate_engine_and_sessionmaker()
        return True
    except PermissionError as exc:
        logger.exception(
            "database_schema_stale_reset_failed_permission_error",
            extra={
                "database_url": settings.database_url,
                "database_path": str(database_path),
                "missing_columns": missing_by_table,
            },
        )
        raise RuntimeError(
            f"Stale SQLite demo database detected at {database_path} but it could not be deleted because the file is locked. Close processes using the database and restart the backend."
        ) from exc


def initialize_database() -> None:
    """Initialize database connectivity, metadata, and seed data."""
    from app.database.seed import seed_database
    from app.models.domain import AIAgentExecution, AISummary, Assignment, AuditLog, Booking, Document, EligibilityAssessment, MissingInformation, Passenger, PolicyChunk, PolicyDocument, PolicyReference, PromptHistory, RefundRequest, Reminder, StatusHistory, ValidationResult

    _ = (Passenger, Booking, RefundRequest, ValidationResult, MissingInformation, PolicyReference, EligibilityAssessment, AISummary, Reminder, Assignment, StatusHistory, AuditLog, PromptHistory, AIAgentExecution, Document, PolicyDocument, PolicyChunk)
    _reset_sqlite_database_if_schema_stale()
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_database(session)
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    logger.info("database_initialized", extra={"database_url": settings.database_url})


def close_database_connections() -> None:
    """Dispose database connections."""
    _dispose_database_resources()
    logger.info("database_connections_closed")


def get_db_session() -> Generator[Session, None, None]:
    """Yield a managed database session."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_database_health() -> dict[str, str]:
    """Return simple database health information."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "healthy", "database": "connected"}
