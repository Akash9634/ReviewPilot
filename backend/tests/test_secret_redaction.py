import json

import pytest

from pr_review import map_added_lines
from secret_redaction import redact_gitleaks_findings


def test_redaction_preserves_clean_lines_crlf_and_diff_mapping():
    patch = "@@ -8 +8,2 @@\r\n REQUEST_TIMEOUT_SECONDS = 10\r\n+API_KEY = 'synthetic-value'\r\n"
    report = b'[{"File":"sample.patch","StartLine":3,"EndLine":3,"Secret":"REDACTED"}]'

    redacted = redact_gitleaks_findings(patch, report, file="sample.patch")

    assert redacted == "@@ -8 +8,2 @@\r\n REQUEST_TIMEOUT_SECONDS = 10\r\n+[REDACTED]\r\n"
    assert map_added_lines(redacted) == map_added_lines(patch) == {3: 9}


def test_redaction_handles_overlapping_multiline_findings_and_preserves_diff_markers():
    patch = "@@ -1,3 +1,3 @@\n first\n-old\n+new\n last"
    report = json.dumps([
        {"File": "sample.patch", "StartLine": 2, "EndLine": 4},
        {"File": "sample.patch", "StartLine": 4, "EndLine": 5},
    ])

    redacted = redact_gitleaks_findings(patch, report, file="sample.patch")

    assert redacted == "@@ -1,3 +1,3 @@\n [REDACTED]\n-[REDACTED]\n+[REDACTED]\n [REDACTED]"
    assert map_added_lines(redacted) == map_added_lines(patch) == {4: 2}


def test_redaction_returns_original_patch_for_clean_report():
    patch = "@@ -0,0 +1 @@\n+REQUEST_TIMEOUT_SECONDS = 10\n"

    assert redact_gitleaks_findings(patch, "[]", file="sample.patch") == patch


@pytest.mark.parametrize(
    "report",
    ["{invalid", "{}", '[{"File":"sample.patch","StartLine":true,"EndLine":2}]'],
)
def test_redaction_rejects_malformed_report(report):
    with pytest.raises(ValueError, match="^Invalid Gitleaks JSON report$"):
        redact_gitleaks_findings("", report, file="sample.patch")


@pytest.mark.parametrize(
    ("file", "start_line", "end_line", "error"),
    [
        ("other.patch", 2, 2, "different file"),
        ("sample.patch", 2, 3, "outside the patch"),
        ("sample.patch", 2, 1, "outside the patch"),
        ("sample.patch", 1, 2, "overlaps a patch header or marker"),
    ],
)
def test_redaction_rejects_locations_that_cannot_be_mapped(file, start_line, end_line, error):
    patch = "@@ -0,0 +1 @@\n+secret content\n"
    report = json.dumps([{"File": file, "StartLine": start_line, "EndLine": end_line}])

    with pytest.raises(ValueError, match=error):
        redact_gitleaks_findings(patch, report, file="sample.patch")
