import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from semgrep_results import SemgrepFinding, parse_semgrep_results


RULES_PATH = Path(__file__).resolve().with_name("semgrep_rules.yml")
SCAN_TIMEOUT_SECONDS = 15


def scan_python_sources(sources: dict[str, bytes]) -> list[SemgrepFinding]:
    """Scan Python source bytes with ReviewPilot's local rule and restore repository paths."""
    if not sources:
        return []

    configured = os.getenv("SEMGREP_EXECUTABLE", "").strip()
    root = RULES_PATH.parents[1]
    local_cli = root / ".venv" / ("Scripts/semgrep.exe" if os.name == "nt" else "bin/semgrep")
    if configured:
        executable = shutil.which(configured)
    else:
        executable = str(local_cli) if local_cli.is_file() else shutil.which("semgrep")
    if executable is None:
        raise RuntimeError("Semgrep executable is unavailable")

    scanner_env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
    scanner_env["PYTHONUTF8"] = "1"

    try:
        with TemporaryDirectory(prefix="reviewpilot-semgrep-") as directory:
            workspace = Path(directory)
            scanner_env["SEMGREP_SETTINGS_FILE"] = str(workspace / "settings.yml")
            scanner_env["SEMGREP_VERSION_CACHE_PATH"] = str(workspace / "version-cache")
            scanner_env["XDG_CONFIG_HOME"] = str(workspace)
            # The Windows scan engine needs a writable temp directory to start its subprocess.
            scanner_env["TEMP"] = str(workspace)
            scanner_env["TMP"] = str(workspace)
            repo_paths: dict[str, str] = {}
            for number, (file, content) in enumerate(sources.items(), start=1):
                local_name = f"source_{number}.py"
                (workspace / local_name).write_bytes(content)
                repo_paths[local_name] = file

            result = subprocess.run(
                [
                    os.path.abspath(executable), "scan", "--config", str(RULES_PATH), "--metrics=off",
                    "--disable-version-check", "--no-git-ignore", "--disable-nosem", "--no-rewrite-rule-ids",
                    "--json", "--quiet", *repo_paths,
                ],
                cwd=workspace,
                env=scanner_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                timeout=SCAN_TIMEOUT_SECONDS,
                check=False,
            )
    except (OSError, subprocess.TimeoutExpired):
        raise RuntimeError("Could not complete the Semgrep scan") from None

    if result.returncode != 0:
        raise RuntimeError("Semgrep scan failed")

    findings = parse_semgrep_results(result.stdout, expected_paths=set(repo_paths))
    for finding in findings:
        name = finding.file.removeprefix("./")
        if name not in repo_paths:
            raise ValueError("Semgrep finding refers to an unexpected file")
        finding.file = repo_paths[name]

    return findings
