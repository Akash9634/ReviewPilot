import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from secret_redaction import GitleaksLocation, parse_gitleaks_locations, redact_gitleaks_locations


FINDINGS_EXIT_CODE = 10
SCAN_TIMEOUT_SECONDS = 10


def scan_and_redact_code(code: str, *, is_patch: bool) -> str:
    """Scan the exact code intended for Gemini and redact detected lines."""
    return redact_gitleaks_locations(code, scan_code_locations(code), file="", is_patch=is_patch)


def scan_code_locations(code: str) -> list[GitleaksLocation]:
    executable = shutil.which("gitleaks")
    if executable is None:
        raise RuntimeError("Gitleaks is not available on PATH")

    # Windows may need SystemRoot to start the process. Keep backend credentials out of its environment.
    scanner_env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
    try:
        with TemporaryDirectory(prefix="reviewpilot-gitleaks-") as directory:
            report_name = "findings.json"
            result = subprocess.run(
                [
                    os.path.abspath(executable), "stdin", "--redact=100", "--no-banner", "--ignore-gitleaks-allow",
                    "--exit-code", str(FINDINGS_EXIT_CODE), "--report-format", "json",
                    "--report-path", report_name,
                ],
                input=code.encode("utf-8"),
                cwd=directory,
                env=scanner_env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=SCAN_TIMEOUT_SECONDS,
                check=False,
            )
            if result.returncode not in (0, FINDINGS_EXIT_CODE):
                raise RuntimeError("Gitleaks scan failed")
            report = (Path(directory) / report_name).read_bytes()
    except subprocess.TimeoutExpired:
        raise RuntimeError("Gitleaks scan timed out") from None
    except (OSError, UnicodeError):
        raise RuntimeError("Could not run Gitleaks or read its report") from None

    findings = parse_gitleaks_locations(report)
    if bool(findings) != (result.returncode == FINDINGS_EXIT_CODE):
        raise RuntimeError("Gitleaks report does not match the scan exit status")

    # Gitleaks stdin reports use an empty file name.
    if any(finding.file for finding in findings):
        raise ValueError("Gitleaks returned an unexpected input path")
    return findings
