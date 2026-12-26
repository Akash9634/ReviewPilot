import json

import pytest

from combined_review import combine_pr_findings, deduplicate_findings
from review_models import CommonFinding, FindingLineType, FindingSeverity, FindingSource, ReviewResult
from secret_redaction import parse_gitleaks_locations
from semgrep_results import parse_semgrep_results


def semgrep_report(severity):
    return parse_semgrep_results(json.dumps({
        "errors": [],
        "results": [{
            "check_id": "avoid-api-key-logging",
            "path": "settings.py",
            "start": {"line": 4},
            "extra": {"severity": severity, "message": "Avoid logging API keys"},
        }],
    }))


def test_combines_gemini_and_scanner_reports_for_one_pr():
    gemini = ReviewResult.model_validate_json('''{"findings": [{
        "file": "model-reported.py", "line": 4, "category": "bug", "severity": "low",
        "message": "Handle missing settings", "suggestion": "Use a default"
    }]}''')
    gitleaks = parse_gitleaks_locations('''[{
        "File": "", "StartLine": 4, "EndLine": 4, "RuleID": "generic-api-key",
        "Secret": "synthetic-credential", "Match": "synthetic-credential",
        "Description": "Possible exposure of synthetic-credential"
    }]''')

    combined = combine_pr_findings(
        [("settings.py", gemini.findings[0])],
        semgrep_report("WARNING"),
        [("settings.py", gitleaks[0])],
    )

    assert [finding.model_dump(mode="json", exclude_none=True) for finding in combined] == [
        {
            "source": "gemini", "file": "settings.py", "line": 4, "line_type": "patch",
            "category": "bug", "severity": "low", "message": "Handle missing settings",
            "suggestion": "Use a default",
        },
        {
            "source": "semgrep", "file": "settings.py", "line": 4, "line_type": "source",
            "category": "security", "severity": "medium", "message": "Avoid logging API keys",
            "rule_id": "avoid-api-key-logging",
        },
        {
            "source": "gitleaks", "file": "settings.py", "line": 4, "line_type": "patch",
            "category": "security", "message": "Potential credential detected in the patch.",
            "rule_id": "generic-api-key",
        },
    ]
    assert all("synthetic-credential" not in finding.model_dump_json() for finding in combined)


def test_empty_results_produce_no_combined_findings():
    assert combine_pr_findings([], [], []) == []


@pytest.mark.parametrize(
    ("reported", "expected"),
    [
        ("INFO", "low"),
        ("WARNING", "medium"),
        ("ERROR", "high"),
        ("LOW", "low"),
        ("MEDIUM", "medium"),
        ("HIGH", "high"),
        ("CRITICAL", "critical"),
        ("unknown", None),
    ],
)
def test_semgrep_severity_mapping(reported, expected):
    combined = combine_pr_findings([], semgrep_report(reported), [])

    assert combined[0].model_dump(mode="json")["severity"] == expected


@pytest.fixture
def common_finding():
    return CommonFinding(
        source="gemini",
        file="settings.py",
        line=4,
        line_type="patch",
        category="security",
        message="Avoid logging API keys",
        severity="medium",
    )


def test_deduplication_keeps_first_occurrence_and_order(common_finding):
    other = common_finding.model_copy(update={"line": 5})
    duplicate = common_finding.model_copy()

    result = deduplicate_findings([common_finding, other, duplicate])

    assert result == [common_finding, other]
    assert result[0] is common_finding


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("source", FindingSource.GITLEAKS),
        ("line_type", FindingLineType.SOURCE),
        ("file", "other_settings.py"),
        ("severity", FindingSeverity.HIGH),
        ("rule_id", "another-rule"),
        ("message", "Protect API keys"),
        ("suggestion", "Remove the logging call"),
    ],
)
def test_deduplication_keeps_findings_that_share_a_line_number(common_finding, field, value):
    distinct = common_finding.model_copy(update={field: value})

    assert deduplicate_findings([common_finding, distinct]) == [common_finding, distinct]


def test_combiner_removes_repeated_tool_findings_in_result_order():
    first = semgrep_report("WARNING")[0]
    second = semgrep_report("ERROR")[0]

    combined = combine_pr_findings([], [first, second, first.model_copy()], [])

    assert [finding.severity for finding in combined] == [FindingSeverity.MEDIUM, FindingSeverity.HIGH]
