import pytest
from sqlalchemy import select

from app.database.seed import SEED_CASES, seed_database
from app.models.domain import Passenger, RefundRequest


class TestSeed:
    def test_seed_creates_records(self, db_session):
        seed_database(db_session)
        passengers = db_session.execute(select(Passenger)).scalars().all()
        refunds = db_session.execute(select(RefundRequest)).scalars().all()

        assert len(passengers) == len(SEED_CASES)
        assert len(refunds) == len(SEED_CASES)

    def test_seed_is_idempotent(self, db_session):
        seed_database(db_session)
        first_count = len(db_session.execute(select(RefundRequest)).scalars().all())

        seed_database(db_session)
        second_count = len(db_session.execute(select(RefundRequest)).scalars().all())

        assert first_count == second_count

    def test_seed_creates_specific_passenger(self, db_session):
        seed_database(db_session)
        sarah = db_session.execute(
            select(Passenger).where(Passenger.passenger_code == "PAX-SJ-001")
        ).scalar_one_or_none()

        assert sarah is not None
        assert sarah.full_name == "Sarah Johnson"
        assert sarah.email == "sarah.johnson@example.com"

    def test_seed_creates_status_history(self, db_session):
        seed_database(db_session)
        from app.models.domain import StatusHistory
        history = db_session.execute(select(StatusHistory)).scalars().all()
        assert len(history) == len(SEED_CASES)
