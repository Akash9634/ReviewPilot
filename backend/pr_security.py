import asyncio
import logging
from dataclasses import dataclass
from typing import Any, Literal

import httpx

from github_client import fetch_file_blob
from gitleaks_scan import scan_code_locations
from secret_redaction import GitleaksLocation, redact_gitleaks_locations
from semgrep_results import SemgrepFinding
from semgrep_scan import scan_python_sources


MAX_FILES_PER_SCAN = 20
SCAN_BUDGET_SECONDS = 30
ScanStatus = Literal["completed", "partial", "failed", "skipped"]
logger = logging.getLogger(__name__)


@dataclass
class PrPatchScan:
    findings: list[tuple[str, GitleaksLocation]]
    redacted_patches: dict[str, str]
    status: ScanStatus


def _scan_status(total: int, completed: int) -> ScanStatus:
    if total == 0:
        return "skipped"
    if completed == 0:
        return "failed"
    return "completed" if completed == total else "partial"


async def scan_pr_patches(
    changed_files: list[dict[str, Any]],
) -> PrPatchScan:
    patches = []
    for item in changed_files:
        file = item.get("filename")
        patch = item.get("patch")
        if isinstance(file, str) and file.strip() and isinstance(patch, str) and patch.strip():
            patches.append((file, patch))

    findings: list[tuple[str, GitleaksLocation]] = []
    redacted_patches: dict[str, str] = {}
    completed = 0
    try:
        async with asyncio.timeout(SCAN_BUDGET_SECONDS):
            for file, patch in patches[:MAX_FILES_PER_SCAN]:
                try:
                    locations = await asyncio.to_thread(scan_code_locations, patch)
                except (RuntimeError, ValueError) as error:
                    logger.warning("PR secret scan failed (%s)", type(error).__name__)
                    continue
                findings.extend((file, location) for location in locations)
                completed += 1
                try:
                    redacted_patches[file] = redact_gitleaks_locations(
                        patch, locations, file="", is_patch=True,
                    )
                except ValueError as error:
                    logger.warning("PR patch withheld after secret scan (%s)", type(error).__name__)
    except TimeoutError:
        logger.warning("PR secret scanning exceeded its time budget")

    return PrPatchScan(findings, redacted_patches, _scan_status(len(patches), completed))


async def scan_pr_python_files(
    client: httpx.AsyncClient, owner: str, repo: str, changed_files: list[dict[str, Any]],
) -> tuple[list[SemgrepFinding], ScanStatus]:
    candidates = []
    for item in changed_files:
        file = item.get("filename")
        if isinstance(file, str) and file.lower().endswith(".py") and item.get("status") != "removed":
            candidates.append((file, item.get("sha")))

    sources: dict[str, bytes] = {}
    try:
        async with asyncio.timeout(SCAN_BUDGET_SECONDS):
            for file, sha in candidates[:MAX_FILES_PER_SCAN]:
                if not isinstance(sha, str):
                    continue
                try:
                    sources[file] = await fetch_file_blob(client, owner, repo, sha)
                except (httpx.HTTPError, ValueError) as error:
                    logger.warning("Could not read file for Semgrep (%s)", type(error).__name__)

            findings = await asyncio.to_thread(scan_python_sources, sources) if sources else []
    except (RuntimeError, ValueError, TimeoutError) as error:
        logger.warning("PR Semgrep scan failed (%s)", type(error).__name__)
        return [], _scan_status(len(candidates), 0)

    return findings, _scan_status(len(candidates), len(sources))
