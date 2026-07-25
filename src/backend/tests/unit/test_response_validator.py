import pytest

from app.core.exceptions import AIServiceError
from app.services.eligibility_service import ResponseValidator


def test_validate_success():
    validator = ResponseValidator()
    raw = (
        '{"eligibility": "eligible", "confidence": 85, "reasoning": "Valid reasoning.", '
        '"policy_references": [{"policy_code": "POL-001", "policy_title": "Test Policy", '
        '"section": "2.1", "rule_summary": "Refund allowed."}], '
        '"missing_information": [], "next_action": "Process refund."}'
    )
    result = validator.validate(raw)
    assert result.eligibility == "eligible"
    assert result.confidence == 85
    assert result.reasoning == "Valid reasoning."
    assert len(result.policy_references) == 1
    assert result.policy_references[0].policy_code == "POL-001"
    assert result.next_action == "Process refund."
    assert result.ai_mode == "llm"


def test_validate_with_reasonings():
    validator = ResponseValidator()
    raw = (
        '{"eligibility": "ineligible", "confidence": 20, "reasoning": "N/A", '
        '"reasoning_steps": ["Step 1: Check fare class", "Step 2: Apply policy"], '
        '"policy_references": [], "missing_information": [], "next_action": "Reject."}'
    )
    result = validator.validate(raw)
    assert result.reasonings == ["Step 1: Check fare class", "Step 2: Apply policy"]
    assert result.eligibility == "ineligible"


def test_validate_with_markdown_code_block():
    validator = ResponseValidator()
    raw = "```json\n{\"eligibility\": \"manual_review\", \"confidence\": 50, \"reasoning\": \"Needs manual check.\", \"policy_references\": [], \"missing_information\": [\"Payment method\"], \"next_action\": \"Assign to reviewer.\"}\n```"
    result = validator.validate(raw)
    assert result.eligibility == "manual_review"
    assert "Payment method" in result.missing_information


def test_validate_clamps_confidence():
    validator = ResponseValidator()
    raw = (
        '{"eligibility": "eligible", "confidence": 150, "reasoning": "High confidence.", '
        '"policy_references": [], "missing_information": [], "next_action": "Process."}'
    )
    result = validator.validate(raw)
    assert result.confidence == 100

    raw2 = (
        '{"eligibility": "eligible", "confidence": -50, "reasoning": "Low confidence.", '
        '"policy_references": [], "missing_information": [], "next_action": "Process."}'
    )
    result2 = validator.validate(raw2)
    assert result2.confidence == 0


def test_validate_invalid_json():
    validator = ResponseValidator()
    with pytest.raises(AIServiceError):
        validator.validate("not valid json")


def test_validate_missing_minimal_fields():
    validator = ResponseValidator()
    raw = '{"eligibility": "eligible", "confidence": 50}'
    result = validator.validate(raw)
    assert result.next_action == "Assign for manual review."
    assert result.reasoning == "No reasoning provided."
    assert result.missing_information == []


def test_parse_policy_references_ignores_non_dict():
    validator = ResponseValidator()
    refs = validator._parse_policy_references(["not_a_dict", {"policy_code": "POL-001", "policy_title": "T", "section": "1", "rule_summary": "R"}])
    assert len(refs) == 1
    assert refs[0].policy_code == "POL-001"


def test_clean_json_strips_backticks():
    validator = ResponseValidator()
    cleaned = validator._clean_json("```json\n{\"key\": \"value\"}\n```")
    assert cleaned == '{"key": "value"}'

    cleaned2 = validator._clean_json("```\n{\"key\": \"value\"}\n```")
    assert cleaned2 == '\n{"key": "value"}\n'
