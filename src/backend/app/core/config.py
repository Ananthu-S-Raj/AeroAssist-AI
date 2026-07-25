from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[4]
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="AeroAssist AI Backend")
    app_version: str = Field(default="1.0.0")
    debug: bool = Field(default=False)
    api_v1_prefix: str = Field(default="/api/v1")
    database_url: str = Field(default="sqlite:///./aeroassist.db")
    openai_api_key: str = Field(default="change-me")
    openai_base_url: str = Field(default="https://api.openai.com/v1")
    openai_model: str = Field(default="gpt-4o-mini")
    gemini_api_key: str = Field(default="change-me")
    gemini_model: str = Field(default="gemini-2.5-flash")
    secret_key: str = Field(default="change-me")
    log_level: str = Field(default="INFO")
    cors_allowed_origins: list[str] = Field(default_factory=lambda: ["*"])
    cors_allow_methods: list[str] = Field(default_factory=lambda: ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
    cors_allow_headers: list[str] = Field(default_factory=lambda: ["*"])

    @computed_field
    @property
    def static_dir(self) -> Path:
        return BASE_DIR / "src" / "backend" / "app" / "static"

    @computed_field
    @property
    def templates_dir(self) -> Path:
        return BASE_DIR / "src" / "backend" / "app" / "templates"

    @computed_field
    @property
    def logs_dir(self) -> Path:
        return BASE_DIR / "logs"

    @computed_field
    @property
    def uploads_dir(self) -> Path:
        return BASE_DIR / "uploads"

    chunk_size: int = Field(default=1000, ge=100, le=10000)
    chunk_overlap: int = Field(default=200, ge=0, le=1000)

    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_embedding_model: str = Field(default="nomic-embed-text")
    ollama_llm_model: str = Field(default="qwen2.5:7b")
    ollama_temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    ollama_timeout: int = Field(default=120, ge=10, le=300)

    chroma_persist_dir: str = Field(default="./chroma_data")
    chroma_collection_name: str = Field(default="policy_chunks")

    policy_max_upload_mb: int = Field(default=25, ge=1, le=100)
    document_max_upload_mb: int = Field(default=10, ge=1, le=100)

    @computed_field
    @property
    def prompts_dir(self) -> Path:
        return BASE_DIR / "src" / "backend" / "app" / "prompts"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
