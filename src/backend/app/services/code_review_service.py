from __future__ import annotations

import ast
from pathlib import Path
import re

from app.core.exceptions import ApplicationError
from app.schemas.code_review import CodeReviewResponse, FileReviewSummary, ReviewFinding

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".html": "html",
    ".css": "css",
    ".js": "javascript",
}

CATEGORY_WEIGHTS = {
    "critical": 20,
    "high": 12,
    "medium": 7,
    "low": 3,
}


class CodeReviewService:
    def review_folder(self, folder_path: str) -> CodeReviewResponse:
        target_path = Path(folder_path).resolve()
        workspace_root = Path.cwd().resolve()

        if not target_path.exists() or not target_path.is_dir():
            raise ApplicationError(message="Selected folder does not exist.", error_code="FOLDER_NOT_FOUND")

        if workspace_root not in [target_path, *target_path.parents] and target_path != workspace_root:
            raise ApplicationError(message="Folder must be inside the current workspace.", error_code="INVALID_FOLDER_SCOPE")

        findings: list[ReviewFinding] = []
        file_summaries: list[FileReviewSummary] = []
        scanned_languages: set[str] = set()

        for file_path in sorted(target_path.rglob("*")):
            if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            language = SUPPORTED_EXTENSIONS[file_path.suffix.lower()]
            scanned_languages.add(language)
            file_findings = self._review_file(file_path, language, workspace_root)
            findings.extend(file_findings)
            file_summaries.append(self._build_file_summary(file_path, language, file_findings, workspace_root))

        overall_score = self._calculate_score(findings)
        overall_severity = self._calculate_severity(findings)
        overall_readiness = self._build_readiness(overall_score, overall_severity)
        recommendations = self._build_recommendations(findings)

        return CodeReviewResponse(
            folder_path=str(target_path.relative_to(workspace_root)),
            scanned_file_count=len(file_summaries),
            scanned_languages=sorted(scanned_languages),
            quality_score=overall_score,
            severity=overall_severity,
            overall_readiness=overall_readiness,
            findings=findings,
            recommendations=recommendations,
            file_summaries=file_summaries,
            ai_mode="mock",
        )

    def _review_file(self, file_path: Path, language: str, workspace_root: Path) -> list[ReviewFinding]:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        relative_path = str(file_path.relative_to(workspace_root)).replace("\\", "/")
        findings: list[ReviewFinding] = []

        findings.extend(self._check_documentation(relative_path, content, language))
        findings.extend(self._check_security(relative_path, content))
        findings.extend(self._check_configuration(relative_path, content))
        findings.extend(self._check_duplication(relative_path, content))
        findings.extend(self._check_readability(relative_path, content))

        if language == "python":
            findings.extend(self._check_python_specific(relative_path, content))
        else:
            findings.extend(self._check_frontend_specific(relative_path, content, language))

        return findings

    def _check_documentation(self, file_path: str, content: str, language: str) -> list[ReviewFinding]:
        if language == "python" and '"""' not in content and "'''" not in content:
            return [
                ReviewFinding(
                    file_path=file_path,
                    category="documentation",
                    severity="medium",
                    summary="Python file has no module or function documentation.",
                    recommendation="Add concise module and key function docstrings to improve maintainability.",
                )
            ]
        return []

    def _check_security(self, file_path: str, content: str) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        if re.search(r"api[_-]?key\s*=\s*['\"][^'\"]+['\"]", content, flags=re.IGNORECASE):
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="security",
                    severity="critical",
                    summary="Potential hard-coded API credential detected.",
                    recommendation="Move secrets to environment variables or secure configuration providers.",
                )
            )
        if "eval(" in content:
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="security",
                    severity="high",
                    summary="Dynamic eval usage increases security risk.",
                    recommendation="Replace eval with safer parsing or explicit control flow.",
                )
            )
        return findings

    def _check_configuration(self, file_path: str, content: str) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        if "http://127.0.0.1:8000" in content or "http://localhost:8000" in content:
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="configuration",
                    severity="medium",
                    summary="Localhost endpoint is hard-coded.",
                    recommendation="Promote API base URL into configurable environment-aware settings.",
                )
            )
        return findings

    def _check_duplication(self, file_path: str, content: str) -> list[ReviewFinding]:
        repeated_lines = [line.strip() for line in content.splitlines() if len(line.strip()) > 40]
        if len(repeated_lines) != len(set(repeated_lines)) and repeated_lines:
            return [
                ReviewFinding(
                    file_path=file_path,
                    category="duplication",
                    severity="low",
                    summary="Repeated long lines suggest possible duplication.",
                    recommendation="Extract repeated logic or repeated strings into helper functions or constants.",
                )
            ]
        return []

    def _check_readability(self, file_path: str, content: str) -> list[ReviewFinding]:
        long_lines = [index + 1 for index, line in enumerate(content.splitlines()) if len(line) > 120]
        if long_lines:
            return [
                ReviewFinding(
                    file_path=file_path,
                    category="readability",
                    severity="low",
                    summary="Very long lines reduce readability.",
                    recommendation="Wrap long expressions and strings for easier review.",
                    line_hint=long_lines[0],
                )
            ]
        return []

    def _check_python_specific(self, file_path: str, content: str) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        try:
            tree = ast.parse(content)
        except SyntaxError as error:
            return [
                ReviewFinding(
                    file_path=file_path,
                    category="maintainability",
                    severity="critical",
                    summary="Python syntax error detected.",
                    recommendation="Resolve syntax errors before release or review completion.",
                    line_hint=error.lineno,
                )
            ]

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if len(node.name) <= 2:
                    findings.append(
                        ReviewFinding(
                            file_path=file_path,
                            category="naming",
                            severity="medium",
                            summary=f"Function name '{node.name}' is not descriptive.",
                            recommendation="Use expressive function names that communicate intent.",
                            line_hint=node.lineno,
                        )
                    )
                if len(node.body) > 30:
                    findings.append(
                        ReviewFinding(
                            file_path=file_path,
                            category="complexity",
                            severity="medium",
                            summary=f"Function '{node.name}' appears lengthy and complex.",
                            recommendation="Split long functions into smaller units with clear responsibilities.",
                            line_hint=node.lineno,
                        )
                    )

            if isinstance(node, ast.Try) and not node.handlers:
                findings.append(
                    ReviewFinding(
                        file_path=file_path,
                        category="exception_handling",
                        severity="high",
                        summary="Try block without explicit exception handlers detected.",
                        recommendation="Handle specific exceptions and provide meaningful recovery or logging.",
                        line_hint=node.lineno,
                    )
                )

        if "except Exception" in content:
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="exception_handling",
                    severity="medium",
                    summary="Broad exception handling can hide actionable failures.",
                    recommendation="Catch specific exceptions where possible and log contextual details.",
                )
            )

        return findings

    def _check_frontend_specific(self, file_path: str, content: str, language: str) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        if language == "javascript" and "catch (error)" not in content and "try {" in content:
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="exception_handling",
                    severity="medium",
                    summary="JavaScript try block appears without visible error capture pattern.",
                    recommendation="Add explicit catch handling with user-facing or diagnostic feedback.",
                )
            )
        if language == "html" and "aria-" not in content:
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="maintainability",
                    severity="low",
                    summary="HTML page has limited accessibility semantics.",
                    recommendation="Add accessible labels, roles, or ARIA attributes where appropriate.",
                )
            )
        if language == "css" and content.count("#") > 20:
            findings.append(
                ReviewFinding(
                    file_path=file_path,
                    category="maintainability",
                    severity="low",
                    summary="High number of hard-coded color values may complicate theme maintenance.",
                    recommendation="Consolidate repeated style values into CSS custom properties.",
                )
            )
        return findings

    def _build_file_summary(self, file_path: Path, language: str, findings: list[ReviewFinding], workspace_root: Path) -> FileReviewSummary:
        return FileReviewSummary(
            file_path=str(file_path.relative_to(workspace_root)).replace("\\", "/"),
            language=language,
            quality_score=self._calculate_score(findings),
            severity=self._calculate_severity(findings),
            findings_count=len(findings),
        )

    def _calculate_score(self, findings: list[ReviewFinding]) -> int:
        score = 100
        for finding in findings:
            score -= CATEGORY_WEIGHTS[finding.severity]
        return max(0, score)

    def _calculate_severity(self, findings: list[ReviewFinding]) -> str:
        if any(finding.severity == "critical" for finding in findings):
            return "critical"
        if any(finding.severity == "high" for finding in findings):
            return "high"
        if any(finding.severity == "medium" for finding in findings):
            return "medium"
        return "low"

    def _build_readiness(self, score: int, severity: str) -> str:
        if severity == "critical" or score < 50:
            return "Not ready for release; address critical maintainability and security concerns first."
        if severity == "high" or score < 70:
            return "Conditionally ready after remediation of high-impact findings."
        if severity == "medium" or score < 85:
            return "Operationally usable with recommended cleanup before wider rollout."
        return "Ready for demonstration and low-risk iteration."

    def _build_recommendations(self, findings: list[ReviewFinding]) -> list[str]:
        unique_recommendations: list[str] = []
        for finding in findings:
            if finding.recommendation not in unique_recommendations:
                unique_recommendations.append(finding.recommendation)
        return unique_recommendations[:10]
