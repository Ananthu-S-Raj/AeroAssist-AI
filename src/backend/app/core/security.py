from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import hashlib
import hmac
import json
from base64 import urlsafe_b64decode, urlsafe_b64encode
from typing import Any

from app.core.config import get_settings


@dataclass(frozen=True)
class RoleConstants:
    """Application role constants."""

    PASSENGER: str = "passenger"
    CUSTOMER_SERVICE_AGENT: str = "customer_service_agent"
    REFUND_REVIEWER: str = "refund_reviewer"
    REFUND_TEAM_LEAD: str = "refund_team_lead"
    ADMINISTRATOR: str = "administrator"


class PasswordHasher:
    """Hash and verify passwords using deterministic SHA-256 based HMAC."""

    def __init__(self, secret_key: str) -> None:
        self._secret_key = secret_key.encode("utf-8")

    def hash_password(self, password: str) -> str:
        digest = hmac.new(self._secret_key, password.encode("utf-8"), hashlib.sha256).hexdigest()
        return f"sha256${digest}"

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        expected_hash = self.hash_password(plain_password)
        return hmac.compare_digest(expected_hash, hashed_password)


class JwtUtility:
    """Minimal JWT utility for signed token generation and verification."""

    def __init__(self, secret_key: str) -> None:
        self._secret_key = secret_key.encode("utf-8")

    def create_token(self, subject: str, expires_in_minutes: int = 30, additional_claims: dict[str, Any] | None = None) -> str:
        header = {"alg": "HS256", "typ": "JWT"}
        expires_at = datetime.now(UTC) + timedelta(minutes=expires_in_minutes)
        payload = {"sub": subject, "exp": int(expires_at.timestamp())}
        if additional_claims:
            payload.update(additional_claims)
        encoded_header = self._encode_segment(header)
        encoded_payload = self._encode_segment(payload)
        signature = self._sign(f"{encoded_header}.{encoded_payload}")
        return f"{encoded_header}.{encoded_payload}.{signature}"

    def verify_token(self, token: str) -> dict[str, Any]:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Invalid token format.")
        encoded_header, encoded_payload, signature = parts
        expected_signature = self._sign(f"{encoded_header}.{encoded_payload}")
        if not hmac.compare_digest(signature, expected_signature):
            raise ValueError("Invalid token signature.")
        payload = self._decode_segment(encoded_payload)
        if int(payload.get("exp", 0)) < int(datetime.now(UTC).timestamp()):
            raise ValueError("Token has expired.")
        return payload

    def _encode_segment(self, value: dict[str, Any]) -> str:
        raw = json.dumps(value, separators=(",", ":")).encode("utf-8")
        return urlsafe_b64encode(raw).decode("utf-8").rstrip("=")

    def _decode_segment(self, value: str) -> dict[str, Any]:
        padding = "=" * (-len(value) % 4)
        decoded = urlsafe_b64decode(f"{value}{padding}".encode("utf-8"))
        return json.loads(decoded.decode("utf-8"))

    def _sign(self, value: str) -> str:
        digest = hmac.new(self._secret_key, value.encode("utf-8"), hashlib.sha256).digest()
        return urlsafe_b64encode(digest).decode("utf-8").rstrip("=")


settings = get_settings()
password_hasher = PasswordHasher(secret_key=settings.secret_key)
jwt_utility = JwtUtility(secret_key=settings.secret_key)
