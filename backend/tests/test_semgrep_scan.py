import json
import subprocess
from pathlib import Path

import pytest

import semgrep_scan


@pytest.fixture
def scan_source_file(monkeypatch, tmp_path):
    file = "nested folder/settings.py"
    content = b"import logging\r\nlogging.info('key %s', api_key)\r\n"
    executable = str(tmp_path / "semgrep.exe")
    monkeypatch.setenv("SEMGREP_EXECUTABLE", executable)
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(semgrep_scan.shutil, "which", lambda name: name)

    def scan(reported_path):
        def run(command, *, cwd, env, **options):
            assert command[0] == executable
            assert command[-1] == "source_1.py"
            assert file not in command
            assert (Path(cwd) / "source_1.py").read_bytes() == content
            assert env["TEMP"] == str(cwd)
            assert "GITHUB_TOKEN" not in env and "GEMINI_API_KEY" not in env
            report = {
                "results": [{
                    "check_id": "avoid-api-key-logging", "path": reported_path,
                    "start": {"line": 2},
                    "extra": {"severity": "WARNING", "message": "Avoid logging API keys"},
                }],
                "errors": [],
                "paths": {"scanned": ["source_1.py"]},
            }
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps(report).encode())

        monkeypatch.setattr(semgrep_scan.subprocess, "run", run)
        return semgrep_scan.scan_python_sources({file: content})

    return scan


def test_semgrep_restores_repository_path_and_preserves_source_line(scan_source_file):
    finding, = scan_source_file("./source_1.py")

    assert finding.file == "nested folder/settings.py"
    assert finding.line == 2
    assert finding.rule_id == "avoid-api-key-logging"


def test_semgrep_rejects_finding_for_a_file_it_did_not_stage(scan_source_file):
    with pytest.raises(ValueError, match="Semgrep finding refers to an unexpected file"):
        scan_source_file("unknown.py")
