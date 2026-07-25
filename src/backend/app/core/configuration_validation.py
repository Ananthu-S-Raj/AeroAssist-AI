from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.config import Settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ConfigurationReport:
    def __init__(self) -> None:
        self.checks: list[dict[str, Any]] = []

    def add(self, item: str, status: str, detail: str = "") -> None:
        self.checks.append({"item": item, "status": status, "detail": detail})

    @property
    def has_critical_failures(self) -> bool:
        return any(c["status"] == "FAIL" for c in self.checks)

    @property
    def summary(self) -> str:
        critical = sum(1 for c in self.checks if c["status"] == "FAIL")
        warnings = sum(1 for c in self.checks if c["status"] == "WARN")
        passed = sum(1 for c in self.checks if c["status"] == "OK")
        return f"{passed} passed, {warnings} warnings, {critical} critical"


def validate_configuration(settings: Settings) -> ConfigurationReport:
    report = ConfigurationReport()

    _check_prompts(settings, report)
    _check_directories(settings, report)
    _check_ollama(settings, report)
    _check_api_keys(settings, report)

    if report.has_critical_failures:
        logger.error(
            "configuration_validation_failed",
            extra={"summary": report.summary, "checks": report.checks},
        )
    else:
        logger.info(
            "configuration_validation_passed",
            extra={"summary": report.summary},
        )

    return report


def _check_prompts(settings: Settings, report: ConfigurationReport) -> None:
    prompts_dir = settings.prompts_dir
    if not prompts_dir.exists():
        report.add("prompts_directory", "FAIL", f"Not found at {prompts_dir}")
        return

    eligibility_dir = prompts_dir / "eligibility"
    required_files = ["system.md", "user.md", "json_repair.txt"]
    missing = [f for f in required_files if not (eligibility_dir / f).exists()]
    if missing:
        report.add("eligibility_prompts", "FAIL", f"Missing files: {missing}")
    else:
        report.add("eligibility_prompts", "OK", str(eligibility_dir))


def _check_directories(settings: Settings, report: ConfigurationReport) -> None:
    for name, path in [
        ("uploads_directory", settings.uploads_dir),
        ("chroma_directory", Path(settings.chroma_persist_dir)),
    ]:
        if not path.exists():
            try:
                path.mkdir(parents=True, exist_ok=True)
                report.add(name, "OK", f"Created at {path}")
            except OSError:
                report.add(name, "FAIL", f"Could not create at {path}")
        else:
            report.add(name, "OK", str(path))


def _check_ollama(settings: Settings, report: ConfigurationReport) -> None:
    base_url = settings.ollama_base_url
    if not base_url or not base_url.startswith("http"):
        report.add("ollama_base_url", "WARN", f"Unusual format: {base_url}")
    else:
        report.add("ollama_base_url", "OK", base_url)

    if settings.ollama_llm_model == "change-me" or not settings.ollama_llm_model:
        report.add("ollama_llm_model", "WARN", "Using default placeholder model")
    else:
        report.add("ollama_llm_model", "OK", settings.ollama_llm_model)

    if settings.ollama_embedding_model == "change-me" or not settings.ollama_embedding_model:
        report.add("ollama_embedding_model", "WARN", "Using default placeholder model")
    else:
        report.add("ollama_embedding_model", "OK", settings.ollama_embedding_model)


def _check_api_keys(settings: Settings, report: ConfigurationReport) -> None:
    checks = [
        ("openai_api_key", settings.openai_api_key),
        ("gemini_api_key", settings.gemini_api_key),
        ("secret_key", settings.secret_key),
    ]
    for name, value in checks:
        if not value or value == "change-me" or value == "replace-with-openai-api-key" or value == "replace-with-gemini-api-key":
            report.add(name, "WARN", "Using default placeholder value")
        else:
            report.add(name, "OK", "Configured")
