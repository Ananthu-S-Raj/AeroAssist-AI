from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.configuration_validation import validate_configuration
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.database.database import close_database_connections, initialize_database
from app.middleware.request_context import RequestContextMiddleware
from app.middleware.request_logging import RequestLoggingMiddleware

settings = get_settings()
configure_logging(settings=settings)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Manage application startup and shutdown lifecycle events."""
    logger.info("application_starting", extra={"app_name": settings.app_name, "version": settings.app_version})
    report = validate_configuration(settings)
    if report.has_critical_failures:
        logger.error("configuration_validation_critical", extra={"summary": report.summary})
    initialize_database()
    yield
    close_database_connections()
    logger.info("application_stopped", extra={"app_name": settings.app_name, "version": settings.app_version})


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(RequestLoggingMiddleware)
register_exception_handlers(app)

app.mount("/static", StaticFiles(directory=str(settings.static_dir)), name="static")
app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
