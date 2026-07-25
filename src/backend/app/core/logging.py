import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from app.core.constants import ACCESS_LOG_FILE_NAME, LOG_FILE_NAME
from app.core.config import Settings


class JsonFormatter(logging.Formatter):
    """Format log records as JSON for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "time": self.formatTime(record, self.datefmt),
        }
        if hasattr(record, "request_id"):
            payload["request_id"] = record.request_id
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


class RequestContextFilter(logging.Filter):
    """Inject default request context values into log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "request_id"):
            record.request_id = "system"
        return True


def _build_stream_handler(level: str) -> logging.Handler:
    handler = logging.StreamHandler()
    handler.setLevel(level)
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RequestContextFilter())
    return handler


def _build_file_handler(log_file: Path, level: str) -> logging.Handler:
    handler = RotatingFileHandler(log_file, maxBytes=1_048_576, backupCount=3, encoding="utf-8")
    handler.setLevel(level)
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RequestContextFilter())
    return handler


def configure_logging(settings: Settings) -> None:
    """Configure application, access, and error logging."""
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    root_logger = logging.getLogger()
    root_logger.setLevel(settings.log_level.upper())
    root_logger.handlers.clear()
    root_logger.addHandler(_build_stream_handler(settings.log_level.upper()))
    root_logger.addHandler(_build_file_handler(settings.logs_dir / LOG_FILE_NAME, settings.log_level.upper()))

    access_logger = logging.getLogger("app.access")
    access_logger.setLevel(settings.log_level.upper())
    access_logger.handlers.clear()
    access_logger.addHandler(_build_file_handler(settings.logs_dir / ACCESS_LOG_FILE_NAME, settings.log_level.upper()))
    access_logger.propagate = False


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger instance."""
    return logging.getLogger(name)
