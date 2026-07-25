from pathlib import Path

API_VERSION = "v1"
DEFAULT_TIMEZONE = "UTC"
HEALTHY_STATUS = "healthy"
UNHEALTHY_STATUS = "unhealthy"
APPLICATION_JSON = "application/json"
BEARER_PREFIX = "Bearer"
DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
REQUEST_ID_HEADER = "X-Request-ID"
LOG_FILE_NAME = "backend.log"
ACCESS_LOG_FILE_NAME = "access.log"
STATIC_MOUNT_PATH = "/static"
ROOT_ROUTE = "/"
VERSION_ROUTE = "/version"
HEALTH_ROUTE = "/health"
BASE_PACKAGE = "app"
ROOT_DIR = Path(__file__).resolve().parents[3]
