import subprocess
from pathlib import Path
from unittest.mock import MagicMock

import pytest

import gitleaks_scan
from gitleaks_scan import scan_and_redact_code


@pytest.fixture
def mock_scanner(monkeypatch, tmp_path):
    monkeypatch.setattr(gitleaks_scan.shutil, "which", lambda name: str(tmp_path / name))

    def configure(exit_code, report):
        def run(command, *, cwd, **kwargs):
            if report is not None:
                (Path(cwd) / "findings.json").write_bytes(report)
            return subprocess.CompletedProcess(command, exit_code)

        scanner = MagicMock(side_effect=run)
        monkeypatch.setattr(gitleaks_scan.subprocess, "run", scanner)
        return scanner

    return configure


def test_clean_scan_pipes_utf8_and_keeps_backend_credentials_out_of_scanner_env(monkeypatch, mock_scanner):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    monkeypatch.setenv("GITHUB_TOKEN", "fake-token")
    scanner = mock_scanner(0, b"[]")
    code = "# café\r\nprint('hello')"

    assert scan_and_redact_code(code, is_patch=False) == code

    arguments, options = scanner.call_args
    assert arguments[0][1] == "stdin"
    assert "--redact=100" in arguments[0]
    assert "--ignore-gitleaks-allow" in arguments[0]
    assert options["input"] == code.encode("utf-8")
    assert options["timeout"] == 10
    assert "GEMINI_API_KEY" not in options["env"]
    assert "GITHUB_TOKEN" not in options["env"]
    assert not Path(options["cwd"]).exists()


@pytest.mark.parametrize(
    ("code", "is_patch", "line", "expected"),
    [
        ("secret contents\nkeep me", False, 1, "[REDACTED]\nkeep me"),
        ("@@ -0,0 +1 @@\n+secret contents", True, 2, "@@ -0,0 +1 @@\n+[REDACTED]"),
    ],
)
def test_scan_redacts_detected_lines(mock_scanner, code, is_patch, line, expected):
    report = f'[{{"File":"","StartLine":{line},"EndLine":{line}}}]'.encode("utf-8")
    mock_scanner(10, report)

    assert scan_and_redact_code(code, is_patch=is_patch) == expected


@pytest.mark.parametrize(
    ("exit_code", "report", "error_type", "message"),
    [
        (2, b"[]", RuntimeError, "Gitleaks scan failed"),
        (0, None, RuntimeError, "Could not run Gitleaks or read its report"),
        (0, b"invalid JSON", ValueError, "Invalid Gitleaks JSON report"),
        (10, b"[]", RuntimeError, "Gitleaks report does not match the scan exit status"),
        (10, b'[{"File":"","StartLine":2,"EndLine":2}]', ValueError, "outside the patch"),
    ],
)
def test_scan_rejects_failed_or_inconsistent_reports(mock_scanner, exit_code, report, error_type, message):
    mock_scanner(exit_code, report)

    with pytest.raises(error_type, match=message):
        scan_and_redact_code("example", is_patch=False)


def test_scan_rejects_missing_executable(monkeypatch):
    monkeypatch.setattr(gitleaks_scan.shutil, "which", lambda name: None)

    with pytest.raises(RuntimeError, match="Gitleaks is not available on PATH"):
        scan_and_redact_code("example", is_patch=False)


def test_scan_reports_timeout_without_exposing_process_output(mock_scanner):
    scanner = mock_scanner(0, b"[]")
    scanner.side_effect = subprocess.TimeoutExpired(["gitleaks"], 10, output="private output")

    with pytest.raises(RuntimeError, match="^Gitleaks scan timed out$"):
        scan_and_redact_code("example", is_patch=False)
