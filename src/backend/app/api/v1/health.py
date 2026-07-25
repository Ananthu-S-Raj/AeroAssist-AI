from fastapi import APIRouter, Depends

from app.core.dependencies import get_app_settings
from app.core.response import build_success_response
from app.database.database import get_database_health

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check(settings=Depends(get_app_settings)):
    """Return application and database health status."""
    health = get_database_health()
    return build_success_response(
        data={
            "status": health["status"],
            "application": settings.app_name,
            "version": settings.app_version,
            "database": health["database"],
        },
        message="Service is healthy.",
    )


@router.get("/")
def root(settings=Depends(get_app_settings)):
    """Return root service metadata."""
    return build_success_response(
        data={
            "application": settings.app_name,
            "version": settings.app_version,
        },
        message="AeroAssist AI backend foundation is running.",
    )



