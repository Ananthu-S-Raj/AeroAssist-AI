import pytest

from app.core.exceptions import ApplicationError
from app.services.code_review_service import CodeReviewService


class TestCodeReviewService:
    def setup_method(self):
        self.service = CodeReviewService()

    def test_review_folder_not_found(self):
        with pytest.raises(ApplicationError):
            self.service.review_folder("/nonexistent/path")

    def test_calculate_score(self):
        from app.schemas.code_review import ReviewFinding

        findings = [
            ReviewFinding(file_path="test.py", category="security", severity="critical", summary="Bad", recommendation="Fix"),
            ReviewFinding(file_path="test.py", category="naming", severity="medium", summary="Bad", recommendation="Fix"),
        ]
        score = self.service._calculate_score(findings)
        assert score == 100 - 20 - 7

    def test_build_readiness_messages(self):
        assert "Not ready" in self.service._build_readiness(40, "critical")
        assert "Conditionally ready" in self.service._build_readiness(60, "high")
        assert "Operationally usable" in self.service._build_readiness(75, "medium")
        assert "Ready for demonstration" in self.service._build_readiness(90, "low")


