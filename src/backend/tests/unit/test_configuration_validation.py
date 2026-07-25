from unittest.mock import MagicMock, PropertyMock, patch

from app.core.configuration_validation import validate_configuration


def test_validate_configuration_creates_report():
    settings = MagicMock()
    settings.ollama_base_url = "http://localhost:11434"
    settings.ollama_llm_model = "qwen2.5:7b"
    settings.ollama_embedding_model = "nomic-embed-text"
    settings.openai_api_key = "real-key"
    settings.gemini_api_key = "real-key"
    settings.secret_key = "real-key"

    with (
        patch("app.core.configuration_validation.Path.exists", return_value=True),
        patch("app.core.configuration_validation.Path.mkdir"),
    ):
        report = validate_configuration(settings)

    assert report.has_critical_failures is False
    assert len(report.checks) > 0


def test_validate_ollama_warns_placeholder():
    settings = MagicMock()
    settings.ollama_base_url = "http://localhost:11434"
    settings.ollama_llm_model = "change-me"
    settings.ollama_embedding_model = "change-me"

    with (
        patch("app.core.configuration_validation.Path.exists", side_effect=[True, True, True]),
        patch("app.core.configuration_validation.Path.mkdir"),
    ):
        report = validate_configuration(settings)

    ollama_warnings = [
        c for c in report.checks
        if c["item"] in ("ollama_llm_model", "ollama_embedding_model") and c["status"] == "WARN"
    ]
    assert len(ollama_warnings) == 2


def test_report_summary():
    from app.core.configuration_validation import ConfigurationReport

    report = ConfigurationReport()
    report.add("check1", "OK")
    report.add("check2", "WARN")
    report.add("check3", "FAIL")

    assert "1 passed" in report.summary
    assert "1 warnings" in report.summary
    assert "1 critical" in report.summary
    assert report.has_critical_failures is True
