from collections.abc import Iterable

from review_models import (
    CommonFinding,
    FindingCategory,
    FindingLineType,
    FindingSeverity,
    FindingSource,
    ReviewFinding,
)
from secret_redaction import GitleaksLocation
from semgrep_results import SemgrepFinding


_SEMGREP_SEVERITIES = {
    "INFO": FindingSeverity.LOW,
    "WARNING": FindingSeverity.MEDIUM,
    "ERROR": FindingSeverity.HIGH,
    "LOW": FindingSeverity.LOW,
    "MEDIUM": FindingSeverity.MEDIUM,
    "HIGH": FindingSeverity.HIGH,
    "CRITICAL": FindingSeverity.CRITICAL,
}


def combine_pr_findings(
    gemini_findings: Iterable[tuple[str, ReviewFinding]],
    semgrep_findings: Iterable[SemgrepFinding],
    gitleaks_patch_findings: Iterable[tuple[str, GitleaksLocation]],
) -> list[CommonFinding]:
    """Combine findings for one PR snapshot. Patch findings carry the original repo path."""
    combined: list[CommonFinding] = []

    for file, finding in gemini_findings:
        combined.append(CommonFinding(
            source=FindingSource.GEMINI,
            file=file,
            line=finding.line,
            line_type=FindingLineType.PATCH,
            category=finding.category,
            message=finding.message,
            severity=finding.severity,
            suggestion=finding.suggestion,
        ))

    for finding in semgrep_findings:
        combined.append(CommonFinding(
            source=FindingSource.SEMGREP,
            file=finding.file,
            line=finding.line,
            line_type=FindingLineType.SOURCE,
            category=FindingCategory.SECURITY,
            message=finding.message,
            severity=_SEMGREP_SEVERITIES.get(finding.severity.upper()),
            rule_id=finding.rule_id,
        ))

    for file, finding in gitleaks_patch_findings:
        combined.append(CommonFinding(
            source=FindingSource.GITLEAKS,
            file=file,
            line=finding.start_line,
            line_type=FindingLineType.PATCH,
            category=FindingCategory.SECURITY,
            message="Potential credential detected in the patch.",
            rule_id=finding.rule_id,
        ))

    return deduplicate_findings(combined)


def deduplicate_findings(findings: Iterable[CommonFinding]) -> list[CommonFinding]:
    """Keep the first occurrence of each exact normalized finding."""
    seen = set()
    unique_findings: list[CommonFinding] = []

    for finding in findings:
        key = (
            finding.source,
            finding.file,
            finding.line_type,
            finding.line,
            finding.category,
            finding.severity,
            finding.rule_id,
            finding.message,
            finding.suggestion,
        )
        if key in seen:
            continue
        seen.add(key)
        unique_findings.append(finding)

    return unique_findings
