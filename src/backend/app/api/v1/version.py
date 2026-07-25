from fastapi import APIRouter, Depends

from app.core.dependencies import get_app_settings
from app.core.response import build_success_response

router = APIRouter(tags=["Version"])


@router.get("/version")
def version_info(settings=Depends(get_app_settings)):
    """Return detailed version metadata."""
    return build_success_response(
        data={
            "application": settings.app_name,
            "version": settings.app_version,
            "debug": settings.debug,
        },
        message="Detailed version information retrieved successfully.",
    )
