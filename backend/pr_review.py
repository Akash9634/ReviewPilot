import asyncio
import logging
import os
import re
from collections import Counter
from html import escape
from pathlib import PurePosixPath
from typing import Any

import httpx

from ai_review import review_code
from github_client import (
    create_github_client,
    fetch_pull_request,
    fetch_pull_request_files,
    publish_inline_review_comment,
    publish_pull_request_comment,
)
from review_models import CommitReviewResult, FindingSeverity, ReviewFinding, ReviewResult


SECRET_ASSIGNMENT = re.compile(
    r"(?im)(\b[\w-]*(?:password|passwd|secret|token|api[_-]?key|access[_-]?key|"
    r"client[_-]?secret|credential)[\w-]*['\"]?[ \t]*[:=][ \t]*)"
    r"(\"(?:\\.|[^\"\\\r\n])*\"|'(?:\\.|[^'\\\r\n])*'|[^\r\n]+)"
)
KNOWN_TOKEN = re.compile(
    r"\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|"
    r"AIza[A-Za-z0-9_-]{35}|(?:AKIA|ASIA)[A-Z0-9]{16}|sk-[A-Za-z0-9_-]{16,})\b"
)
AUTH_HEADER = re.compile(r"(?i)\b(Bearer|Basic)[ \t]+[A-Za-z0-9._~+/=-]+")
URL_CREDENTIALS = re.compile(r"(://)[^\s/@]+:[^\s/@]+@")
PRIVATE_KEY = re.compile(r"-----(?:BEGIN|END) [A-Z ]*PRIVATE KEY-----")
HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?: .*)?$")
logger = logging.getLogger(__name__)


def is_authorized_repository(repository: str) -> bool:
    configured = os.getenv("AI_REVIEW_REPOSITORIES", "").split(",")
    allowed_repositories = {name.strip().casefold() for name in configured}
    return bool(repository) and repository.casefold() in allowed_repositories


def require_authorized_repository(repository: str) -> None:
    if not is_authorized_repository(repository):
        raise PermissionError("Repository is not authorized for AI review")


def redact_assignment(match: re.Match[str]) -> str:
    prefix, value = match.groups()
    if value[0] in {"'", '"'} and value[-1] == value[0]:
        return f"{prefix}{value[0]}[REDACTED]{value[0]}"
    return f"{prefix}[REDACTED]"


def sanitize_patch(file: str, patch: str) -> str | None:
    path = PurePosixPath(file)
    filename = path.name.lower()
    if (
        filename.startswith(".env")
        or filename in {"id_rsa", "id_ed25519", "credentials", "credentials.json", ".npmrc", ".pypirc"}
        or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}
        or KNOWN_TOKEN.search(file)
        or PRIVATE_KEY.search(patch)
    ):
        return None

    patch = SECRET_ASSIGNMENT.sub(redact_assignment, patch)
    patch = KNOWN_TOKEN.sub("[REDACTED]", patch)
    patch = AUTH_HEADER.sub(r"\1 [REDACTED]", patch)
    return URL_CREDENTIALS.sub(r"\1[REDACTED]@", patch)


def prepare_changed_files(changed_files: list[dict[str, Any]]) -> list[tuple[str, str]]:
    patches = []
    for changed_file in changed_files:
        file = changed_file.get("filename")
        patch = changed_file.get("patch")
        if not isinstance(file, str) or not file.strip():
            continue
        if not isinstance(patch, str) or not patch.strip():
            continue
        if changed_file.get("status") == "removed":
            continue

        sanitized = sanitize_patch(file, patch)
        if sanitized is not None:
            patches.append((file, sanitized))

    return patches


async def prepare_pull_request(owner: str, repo: str, pull_number: int) -> list[tuple[str, str]]:
    require_authorized_repository(f"{owner}/{repo}")

    async with create_github_client() as client:
        changed_files = await fetch_pull_request_files(client, owner, repo, pull_number)

    return prepare_changed_files(changed_files)


async def review_patch_findings(
    repository: str, patches: list[tuple[str, str]]
) -> list[tuple[str, ReviewFinding]]:
    require_authorized_repository(repository)
    findings: list[tuple[str, ReviewFinding]] = []

    for file, patch in patches:
        sanitized = sanitize_patch(file, patch)
        if sanitized is None or not sanitized.strip():
            continue
        result = await review_code(sanitized, file=file)
        findings.extend((file, finding) for finding in result.findings)

    return findings


async def review_prepared_patches(repository: str, patches: list[tuple[str, str]]) -> ReviewResult:
    findings = await review_patch_findings(repository, patches)
    return ReviewResult(findings=[finding for _, finding in findings])


def format_report_text(text: str) -> str:
    sanitized = sanitize_patch("summary.txt", text)
    if sanitized is None:
        return "[REDACTED]"
    plain_text = " ".join(sanitized.split())
    escaped = escape(plain_text, quote=False).replace("@", "&#64;")
    return re.sub(r"([\\`*_{}\[\]()#!|])", r"\\\1", escaped)


def map_added_lines(patch: str) -> dict[int, int]:
    """Map one-based patch lines to new file lines for complete diff hunks."""
    added_lines: dict[int, int] = {}
    new_line = 0
    old_remaining = 0
    new_remaining = 0
    in_hunk = False

    patch_lines = patch.split("\n")
    if patch_lines[-1] == "":
        patch_lines.pop()

    for patch_line, text in enumerate(patch_lines, start=1):
        text = text.rstrip("\r")

        header = HUNK_HEADER.fullmatch(text)
        if header:
            if old_remaining or new_remaining:
                return {}
            old_start, old_count, new_start, new_count = header.groups()
            old_remaining = int(old_count) if old_count is not None else 1
            new_remaining = int(new_count) if new_count is not None else 1
            new_line = int(new_start)
            if (old_remaining and int(old_start) == 0) or (new_remaining and new_line == 0):
                return {}
            in_hunk = True
            continue

        if not in_hunk:
            return {}
        if text == r"\ No newline at end of file":
            continue
        if text.startswith("+") and new_remaining > 0:
            added_lines[patch_line] = new_line
            new_line += 1
            new_remaining -= 1
        elif text.startswith("-") and old_remaining > 0:
            old_remaining -= 1
        elif text.startswith(" ") and old_remaining > 0 and new_remaining > 0:
            old_remaining -= 1
            new_remaining -= 1
            new_line += 1
        else:
            return {}

    if old_remaining or new_remaining:
        return {}
    return added_lines


async def publish_inline_findings(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
    pull_number: int,
    head_sha: str,
    patches: list[tuple[str, str]],
    result: ReviewResult,
) -> None:
    added_lines = {file: map_added_lines(patch) for file, patch in patches}
    valid_findings = []
    for finding in result.findings:
        line = added_lines.get(finding.file, {}).get(finding.line)
        if line is not None:
            valid_findings.append((finding, line))
    if not valid_findings:
        return

    for finding, line in valid_findings:
        if not await is_current_head(client, owner, repo, pull_number, head_sha):
            return
        body = (
            f"**ReviewPilot: {finding.severity.value.capitalize()} · {finding.category.value}**\n\n"
            f"{format_report_text(finding.message)}\n\n"
            f"**Suggested improvement:** {format_report_text(finding.suggestion)}\n\n"
            "AI-generated potential issue. Please verify before applying the suggestion."
        )
        try:
            await publish_inline_review_comment(
                client, owner, repo, pull_number, commit_id=head_sha,
                file=finding.file, line=line, body=body,
            )
        except (httpx.HTTPError, ValueError) as error:
            logger.warning("Inline comment publication failed (%s)", type(error).__name__)


async def is_current_head(
    client: httpx.AsyncClient, owner: str, repo: str, pull_number: int, head_sha: str
) -> bool:
    try:
        details = await fetch_pull_request(client, owner, repo, pull_number)
        if details.get("head", {}).get("sha") == head_sha:
            return True
        logger.warning("Review skipped: PR head no longer matches the review event")
    except (httpx.HTTPError, ValueError, AttributeError):
        logger.warning("Review skipped: unable to verify the PR head")
    return False


def format_review_summary(
    result: ReviewResult, changed_count: int, reviewed_count: int, *, commit_sha: str | None = None
) -> str:
    lines = [
        "## ReviewPilot AI Review",
        "",
    ]
    if commit_sha:
        lines.extend([f"Reviewed commit: `{commit_sha}`", ""])
    lines.extend([
        f"Changed files detected: **{changed_count}**.",
        f"Reviewable files analysed: **{reviewed_count}**.",
        "",
        "AI-generated findings are potential issues and require developer review.",
    ])
    if not reviewed_count:
        lines.extend(["", "No reviewable code patches were available."])
        return "\n".join(lines)

    counts = Counter(finding.severity for finding in result.findings)
    lines.extend(["", f"**Potential findings: {len(result.findings)}**", ""])
    for severity in reversed(FindingSeverity):
        lines.append(f"- {severity.value.capitalize()}: {counts[severity]}")

    if not result.findings:
        lines.extend(["", "Gemini reported no findings in the reviewed patches."])

    for finding in sorted(
        result.findings, key=lambda item: list(FindingSeverity).index(item.severity), reverse=True
    ):
        lines.extend([
            "",
            f"### {finding.severity.value.capitalize()} · {finding.category.value}",
            f"File: {format_report_text(finding.file)} (patch line {finding.line})",
            "",
            format_report_text(finding.message),
            "",
            f"**Suggested improvement:** {format_report_text(finding.suggestion)}",
        ])

    return "\n".join(lines)


async def review_and_publish_summary(
    owner: str, repo: str, pull_number: int, head_sha: str,
) -> None:
    repository = f"{owner}/{repo}"
    if not is_authorized_repository(repository):
        return

    try:
        async with create_github_client() as client:
            if "Authorization" not in client.headers:
                logger.warning("AI review summary was not published: GitHub token unavailable")
                return
            if not await is_current_head(client, owner, repo, pull_number, head_sha):
                return
            changed_files = await fetch_pull_request_files(client, owner, repo, pull_number)
            if not await is_current_head(client, owner, repo, pull_number, head_sha):
                return

            patches = prepare_changed_files(changed_files)
            inline_result = None
            try:
                findings = await asyncio.wait_for(review_patch_findings(repository, patches), timeout=120)
                review = CommitReviewResult(
                    commit_sha=head_sha,
                    result=ReviewResult(findings=[finding for _, finding in findings]),
                )
                comment = format_review_summary(
                    review.result, len(changed_files), len(patches), commit_sha=review.commit_sha,
                )
                inline_result = ReviewResult(
                    findings=[finding for file, finding in findings if finding.file == file]
                )
            except Exception as error:
                logger.warning("AI review failed (%s)", type(error).__name__)
                comment = (
                    "## ReviewPilot AI Review\n\n"
                    f"Attempted commit: `{head_sha}`\n\n"
                    f"Changed files detected: **{len(changed_files)}**.\n\n"
                    "AI review could not be completed. No conclusion about code quality was reached."
                )

            if not await is_current_head(client, owner, repo, pull_number, head_sha):
                return
            await publish_pull_request_comment(client, owner, repo, pull_number, comment)
            if inline_result is not None:
                await publish_inline_findings(
                    client, owner, repo, pull_number, head_sha, patches, inline_result
                )
    except Exception as error:
        logger.warning("AI review processing or publication failed (%s)", type(error).__name__)
