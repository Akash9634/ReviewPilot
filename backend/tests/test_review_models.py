import pytest
from pydantic import ValidationError

from review_models import CommitReviewResult, FindingCategory, FindingSeverity, ReviewFinding, ReviewResult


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
