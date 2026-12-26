import json

import pytest

from semgrep_results import parse_semgrep_results


@pytest.fixture
def report_data():
    return {
        "results": [
            {
                "check_id": "avoid-api-key-logging",
                "path": "logging_sample.py",
                "start": {"line": 4, "col": 5},
                "extra": {
                    "severity": "WARNING",
                    "message": "Report the connection status without logging the API key.",
                    "lines": "example source excerpt",
                },
            }
        ],
        "errors": [],
    }


def test_parse_semgrep_results_keeps_finding_details(report_data):
    findings = parse_semgrep_results(json.dumps(report_data).encode("utf-8"))

    assert [finding.model_dump() for finding in findings] == [
        {
            "rule_id": "avoid-api-key-logging",
            "file": "logging_sample.py",
            "line": 4,
            "severity": "WARNING",
            "message": "Report the connection status without logging the API key.",
        }
    ]


def test_parse_semgrep_results_accepts_clean_report():
    assert parse_semgrep_results('{"results": [], "errors": []}') == []


def test_parse_semgrep_results_checks_requested_file_coverage():
    report = '{"results": [], "errors": [], "paths": {"scanned": ["./source_1.py"]}}'

    assert parse_semgrep_results(report, expected_paths={"source_1.py"}) == []
    with pytest.raises(ValueError, match="Semgrep did not scan every requested source file"):
        parse_semgrep_results(report, expected_paths={"source_1.py", "source_2.py"})


@pytest.mark.parametrize("report_json", ["{invalid", '{"results": []}'])
def test_parse_semgrep_results_rejects_invalid_reports(report_json):
    with pytest.raises(ValueError, match="^Invalid Semgrep JSON report$"):
        parse_semgrep_results(report_json)


@pytest.mark.parametrize("line", [0, "4", True])
def test_parse_semgrep_results_rejects_invalid_lines(report_data, line):
    report_data["results"][0]["start"]["line"] = line

    with pytest.raises(ValueError, match="^Invalid Semgrep JSON report$"):
        parse_semgrep_results(json.dumps(report_data))


def test_parse_semgrep_results_rejects_partial_results_if_scan_has_errors(report_data):
    report_data["errors"] = [{"message": "Example source parsing error"}]

    with pytest.raises(ValueError, match="^Semgrep reported scan errors$"):
        parse_semgrep_results(json.dumps(report_data))
