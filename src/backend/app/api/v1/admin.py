from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_database_session
from app.core.response import build_success_response
from app.database.seed import seed_database

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/seed-data", status_code=status.HTTP_200_OK)
def seed_demo_data(session: Session = Depends(get_database_session)):
    """Run database seed so demo data becomes available through API flows."""
    seed_database(session)
    return build_success_response(
        data={
            "seeded": True,
            "message": "Seed process executed. If data already existed, seeding was skipped safely.",
        },
        message="Database seed completed successfully.",
    )
