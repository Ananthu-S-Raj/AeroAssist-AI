class BaseService:
    """Base service abstraction for application services."""

    service_name = "base_service"

    def metadata(self) -> dict[str, str]:
        return {"service_name": self.service_name}
