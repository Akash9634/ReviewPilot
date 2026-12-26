import pytest
from pydantic import ValidationError

from review_models import (
    CommitReviewResult,
    CommonFinding,
    FindingCategory,
    FindingLineType,
    FindingSeverity,
    FindingSource,
    ReviewFinding,
    ReviewResult,
)


@pytest.fixture
def finding_data():
    return {
        "file": "calculator.py",
        "line": 2,
        "category": "bug",
        "severity": "high",
        "message": "Possible division by zero",
        "suggestion": "Validate the divisor before division",
    }


def test_review_result_validates_and_serializes_findings(finding_data):
    result = ReviewResult.model_validate({"findings": [finding_data]})

    assert isinstance(result.findings[0], ReviewFinding)
    assert result.findings[0].category == FindingCategory.BUG
    assert result.findings[0].severity == FindingSeverity.HIGH
    assert result.model_dump(mode="json") == {"findings": [finding_data]}


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("severity", "unknown"),
        ("category", "unknown"),
        ("line", 0),
        ("line", -1),
        ("line", "2"),
        ("line", True),
        ("file", ""),
        ("message", ""),
        ("suggestion", ""),
        ("suggestion", "   "),
    ],
)
def test_review_finding_rejects_invalid_fields(finding_data, field, value):
    finding_data[field] = value

    with pytest.raises(ValidationError) as error:
        ReviewFinding.model_validate(finding_data)

    assert error.value.errors()[0]["loc"] == (field,)


def test_review_result_accepts_empty_findings():
    result = ReviewResult.model_validate({"findings": []})

    assert result.findings == []


def test_review_result_rejects_missing_findings():
    with pytest.raises(ValidationError) as error:
        ReviewResult.model_validate({})

    assert error.value.errors()[0]["loc"] == ("findings",)


def test_review_result_rejects_invalid_nested_finding(finding_data):
    finding_data["line"] = 0

    with pytest.raises(ValidationError) as error:
        ReviewResult.model_validate({"findings": [finding_data]})

    assert error.value.errors()[0]["loc"] == ("findings", 0, "line")


def test_commit_review_associates_findings_without_changing_gemini_schema(finding_data):
    result = ReviewResult.model_validate({"findings": [finding_data]})
    review = CommitReviewResult(commit_sha="a" * 40, result=result)

    assert review.model_dump(mode="json") == {
        "commit_sha": "a" * 40,
        "result": {"findings": [finding_data]},
    }
    assert set(ReviewResult.model_json_schema()["properties"]) == {"findings"}


def test_commit_review_rejects_invalid_commit_sha():
    with pytest.raises(ValidationError):
        CommitReviewResult(commit_sha="invalid", result=ReviewResult(findings=[]))


def test_common_finding_represents_a_gemini_patch_finding(finding_data):
    finding = CommonFinding.model_validate({
        **finding_data,
        "source": "gemini",
        "line_type": "patch",
    })

    assert finding.source is FindingSource.GEMINI
    assert finding.line_type is FindingLineType.PATCH
    assert finding.severity is FindingSeverity.HIGH
    assert finding.suggestion == finding_data["suggestion"]
    assert finding.rule_id is None


def test_common_finding_represents_a_semgrep_source_line():
    data = {
        "source": "semgrep",
        "file": "logging_sample.py",
        "line": 4,
        "line_type": "source",
        "category": "security",
        "message": "Avoid logging API keys",
        "rule_id": "avoid-api-key-logging",
    }
    finding = CommonFinding.model_validate(data)

    assert finding.source is FindingSource.SEMGREP
    assert finding.line_type is FindingLineType.SOURCE
    assert finding.model_dump(mode="json", exclude_none=True) == data


@pytest.fixture
def gitleaks_finding_data():
    return {
        "source": "gitleaks",
        "file": "config.py",
        "line": 2,
        "line_type": "patch",
        "category": "security",
        "message": "Possible credential in the patch",
        "rule_id": "generic-api-key",
    }


def test_common_finding_represents_gitleaks_without_inventing_severity(gitleaks_finding_data):
    finding = CommonFinding.model_validate(gitleaks_finding_data)

    assert finding.source is FindingSource.GITLEAKS
    assert finding.severity is None
    assert finding.suggestion is None
    assert finding.model_dump(mode="json", exclude_none=True) == gitleaks_finding_data


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("line", 0),
        ("line", "2"),
        ("line", True),
        ("source", "unknown"),
        ("line_type", "unknown"),
        ("severity", "urgent"),
        ("secret", "synthetic-value"),
    ],
)
def test_common_finding_rejects_invalid_fields(gitleaks_finding_data, field, value):
    with pytest.raises(ValidationError) as error:
        CommonFinding.model_validate({**gitleaks_finding_data, field: value})

    assert error.value.errors(include_input=False)[0]["loc"] == (field,)


def test_gemini_schema_does_not_include_internal_finding_fields():
    schema = ReviewResult.model_json_schema()

    assert schema["properties"]["findings"]["items"]["$ref"] == "#/$defs/ReviewFinding"
    assert set(schema["$defs"]["ReviewFinding"]["properties"]) == {
        "file", "line", "category", "severity", "message", "suggestion",
    }
