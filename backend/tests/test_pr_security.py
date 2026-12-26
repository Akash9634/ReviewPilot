import asyncio
from unittest.mock import MagicMock

import pr_security
from combined_review import combine_pr_findings
from pr_review import format_review_summary, prepare_changed_files
from secret_redaction import parse_gitleaks_locations


def test_partial_secret_scan_keeps_successful_findings_and_withholds_failed_patch(monkeypatch):
    failed_patch = "@@ -0,0 +1 @@\n+unscanned content"
    detected_patch = "@@ -0,0 +1 @@\n+synthetic credential"
    changed_files = [
        {"filename": "failed.py", "patch": failed_patch},
        {"filename": "detected.py", "patch": detected_patch},
    ]
    detections = parse_gitleaks_locations(
        '[{"File":"","StartLine":2,"EndLine":2,"RuleID":"generic-api-key"}]'
    )
    scanner = MagicMock(side_effect=[RuntimeError("local scanner failure"), detections])
    monkeypatch.setattr(pr_security, "scan_code_locations", scanner)

    result = asyncio.run(pr_security.scan_pr_patches(changed_files))

    assert result.status == "partial"
    assert prepare_changed_files(changed_files, scanned_patches=result.redacted_patches) == [
        ("detected.py", "@@ -0,0 +1 @@\n+[REDACTED]"),
    ]
    report = format_review_summary(
        combine_pr_findings([], [], result.findings), head_sha="a" * 40,
        changed_count=2, reviewed_count=1, ai_status="completed",
        semgrep_status="skipped", gitleaks_status=result.status,
    )
    assert "- Gitleaks: **partial**" in report
    assert "detected.py (patch line 2)" in report
    assert "generic-api-key" in report
    assert "synthetic credential" not in report


def test_detection_on_diff_header_is_reportable_but_patch_is_withheld(monkeypatch):
    diff = "@@ -0,0 +1 @@ synthetic header content\n+ordinary line"
    changed_files = [{"filename": "settings.py", "patch": diff}]
    detections = parse_gitleaks_locations(
        '[{"File":"","StartLine":1,"EndLine":1,"RuleID":"generic-api-key"}]'
    )
    monkeypatch.setattr(pr_security, "scan_code_locations", MagicMock(return_value=detections))

    result = asyncio.run(pr_security.scan_pr_patches(changed_files))

    assert result.status == "completed"
    assert result.findings == [("settings.py", detections[0])]
    assert prepare_changed_files(changed_files, scanned_patches=result.redacted_patches) == []
