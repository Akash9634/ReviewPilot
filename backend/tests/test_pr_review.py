import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

import pr_review
import pr_security
from review_models import ReviewResult


@pytest.fixture
def authorized_repository(monkeypatch):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/demo")
    return "example/demo"


@pytest.mark.parametrize("configured", ["", "example/other"])
def test_unauthorized_repository_is_rejected_before_fetch_or_review(monkeypatch, configured):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", configured)
    client_factory = MagicMock()
    review = AsyncMock()
    monkeypatch.setattr(pr_review, "create_github_client", client_factory)
    monkeypatch.setattr(pr_review, "review_code", review)

    with pytest.raises(PermissionError):
        asyncio.run(pr_review.prepare_pull_request("example", "demo", 1))
    with pytest.raises(PermissionError):
        asyncio.run(pr_review.review_prepared_patches("example/demo", [("a.py", "+x = 1")]))

    client_factory.assert_not_called()
    review.assert_not_awaited()


def test_authorization_matches_repository_case_insensitively(monkeypatch):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/other, Example/Demo ")
    pr_review.require_authorized_repository("EXAMPLE/DEMO")

    with pytest.raises(PermissionError):
        pr_review.require_authorized_repository("example/demo-extra")


def test_sanitize_patch_redacts_credential_values_and_preserves_lines():
    patch = (
        '+password = "dummy-password"\n'
        '+"api_key": "dummy-key",\n'
        '+header = "Bearer dummy-token"\n'
        '+url = "postgresql://demo:dummy-db-password@localhost/db"\n'
        '+value = "ghp_dummyGithubToken12345"\n'
        '+print("hello")'
    )

    sanitized = pr_review.sanitize_patch("example.py", patch)

    assert sanitized.count("[REDACTED]") == 5
    assert "dummy" not in sanitized
    assert sanitized.count("\n") == patch.count("\n")
    assert '+print("hello")' in sanitized


@pytest.mark.parametrize("file", [".env", "config/.env.production", "cert.pem", "id_rsa", "credentials.json"])
def test_sensitive_files_are_omitted(file):
    assert pr_review.sanitize_patch(file, "+sensitive data") is None


def test_private_key_patch_is_omitted():
    patch = "+-----BEGIN PRIVATE KEY-----\n+dummy-private-key\n+-----END PRIVATE KEY-----"
    assert pr_review.sanitize_patch("example.py", patch) is None


def test_prepare_pull_request_filters_and_sanitizes_patches(monkeypatch, authorized_repository):
    client_factory = MagicMock()
    fetch = AsyncMock(return_value=[
        {"filename": "calculator.py", "patch": '+password = "dummy-secret"'},
        {"filename": "image.png"},
        {"filename": "empty.py", "patch": ""},
        {"filename": ".env", "patch": "+PASSWORD=dummy"},
        {"filename": "deleted.py", "status": "removed", "patch": "-print(1)"},
    ])
    monkeypatch.setattr(pr_review, "create_github_client", client_factory)
    monkeypatch.setattr(pr_review, "fetch_pull_request_files", fetch)

    patches = asyncio.run(pr_review.prepare_pull_request("example", "demo", 1))

    assert patches == [("calculator.py", '+password = "[REDACTED]"')]
    client = client_factory.return_value.__aenter__.return_value
    fetch.assert_awaited_once_with(client, "example", "demo", 1)
    client_factory.return_value.__aexit__.assert_awaited_once()


def test_review_prepared_patches_collects_findings_and_rechecks_sanitization(
    monkeypatch, authorized_repository
):
    result = ReviewResult.model_validate({"findings": [{
        "file": "calculator.py",
        "line": 1,
        "category": "security",
        "severity": "high",
        "message": "Hardcoded credential",
        "suggestion": "Use an environment variable",
    }]})
    review = AsyncMock(side_effect=[result, ReviewResult(findings=[])])
    monkeypatch.setattr(pr_review, "review_code", review)

    combined = asyncio.run(pr_review.review_prepared_patches(authorized_repository, [
        ("calculator.py", '+password = "dummy-secret"'),
        ("other.py", "+print(1)"),
        (".env", "+password=dummy"),
    ]))

    assert combined == result
    assert review.await_count == 2
    review.assert_any_await('+password = "[REDACTED]"', file="calculator.py", is_patch=True)
    review.assert_any_await("+print(1)", file="other.py", is_patch=True)


def test_no_reviewable_patches_returns_empty_result(monkeypatch, authorized_repository):
    review = AsyncMock()
    monkeypatch.setattr(pr_review, "review_code", review)

    result = asyncio.run(pr_review.review_prepared_patches(authorized_repository, []))

    assert result.findings == []
    review.assert_not_awaited()


def test_review_summary_distinguishes_empty_review_and_no_reviewable_files():
    shared = {"head_sha": "a" * 40, "changed_count": 2, "gitleaks_status": "completed", "semgrep_status": "skipped"}
    reviewed = pr_review.format_review_summary([], reviewed_count=1, ai_status="completed", **shared)
    skipped = pr_review.format_review_summary([], reviewed_count=0, ai_status="skipped", **shared)

    assert "Reviewable files analysed: **1**" in reviewed
    assert "Gemini reported no findings" in reviewed
    assert "No reviewable code patches were available" in skipped
    assert "Gemini reported no findings" not in skipped


def test_report_text_escapes_untrusted_markup_and_redacts_credentials():
    text = pr_review.format_report_text('![image](https://example.com) <script> @someone password="dummy"')

    assert "![image]" not in text
    assert "<script>" not in text
    assert "@someone" not in text
    assert "dummy" not in text
    assert "REDACTED" in text


def test_map_added_lines_handles_context_deletions_and_multiple_hunks():
    patch = (
        "@@ -10,2 +10,2 @@\n"
        " total = sum(rolls)\n"
        "-adjusted = total + modifier\n"
        "+adjusted = total - modifier\n"
        "@@ -35 +35,2 @@ another_function\n"
        " print(total)\n"
        "+print(adjusted)\n"
        "\\ No newline at end of file\n"
    )

    assert pr_review.map_added_lines(patch) == {4: 11, 7: 36}


def test_map_added_lines_handles_new_file_and_empty_added_line():
    patch = "@@ -0,0 +1,3 @@\n+first\n+\n+last"

    assert pr_review.map_added_lines(patch) == {2: 1, 3: 2, 4: 3}


@pytest.mark.parametrize("patch", [
    "+without-header",
    "@@ -0,0 +1,2 @@\n+truncated",
    "@@ -0,0 +1 @@\n+first\n+unexpected",
    "@@ -0,0 +0,1 @@\n+invalid",
    "@@ -1,2 +1 @@\n old\n-invalid\n-invalid-again",
    "@@ -0,0 +1,2 @@\n+first\n@@ -0,0 +10 @@\n+second",
])
def test_map_added_lines_rejects_incomplete_or_invalid_patches(patch):
    assert pr_review.map_added_lines(patch) == {}


def test_inline_finding_must_match_the_file_sent_to_gemini(monkeypatch, authorized_repository):
    monkeypatch.setattr(pr_security, "scan_code_locations", lambda patch: [])
    first_result = ReviewResult.model_validate({"findings": [{
        "file": "second.py", "line": 2, "category": "bug", "severity": "medium",
        "message": "Potential issue", "suggestion": "Fix the calculation",
    }]})
    monkeypatch.setattr(pr_review, "review_code", AsyncMock(
        side_effect=[first_result, ReviewResult(findings=[])]
    ))
    client_factory = MagicMock()
    client = client_factory.return_value.__aenter__.return_value
    client.headers = {"Authorization": "Bearer test-token"}
    monkeypatch.setattr(pr_review, "create_github_client", client_factory)
    summary = AsyncMock()
    inline = AsyncMock()
    monkeypatch.setattr(pr_review, "publish_pull_request_comment", summary)
    monkeypatch.setattr(pr_review, "publish_inline_review_comment", inline)
    monkeypatch.setattr(pr_review, "fetch_pull_request", AsyncMock(
        return_value={"head": {"sha": "a" * 40}}
    ))
    monkeypatch.setattr(pr_review, "fetch_pull_request_files", AsyncMock(return_value=[
        {"filename": "first.py", "patch": "@@ -0,0 +1 @@\n+first"},
        {"filename": "second.py", "patch": "@@ -0,0 +1 @@\n+second"},
    ]))

    asyncio.run(pr_review.review_and_publish_summary("example", "demo", 1, "a" * 40))

    assert "Potential findings: 1" in summary.call_args.args[-1]
    inline.assert_not_awaited()


def test_rejected_inline_comment_does_not_stop_other_valid_findings(monkeypatch):
    import httpx

    head_sha = "a" * 40
    client = MagicMock()
    monkeypatch.setattr(pr_review, "fetch_pull_request", AsyncMock(
        return_value={"head": {"sha": head_sha}}
    ))
    request = httpx.Request("POST", "https://api.github.com/repos/example/demo/pulls/1/comments")
    rejected = httpx.HTTPStatusError("Invalid line", request=request, response=httpx.Response(422))
    publish = AsyncMock(side_effect=[rejected, 123])
    monkeypatch.setattr(pr_review, "publish_inline_review_comment", publish)
    findings = [{
        "file": "calculator.py", "line": line, "category": "bug", "severity": "medium",
        "message": "Potential issue", "suggestion": "Fix the calculation",
    } for line in (2, 3)]

    asyncio.run(pr_review.publish_inline_findings(
        client, "example", "demo", 1, head_sha,
        [("calculator.py", "@@ -0,0 +10,2 @@\n+first\n+second")],
        ReviewResult.model_validate({"findings": findings}),
    ))

    assert [call.kwargs["line"] for call in publish.await_args_list] == [10, 11]


def test_head_change_between_inline_comments_stops_publication(monkeypatch):
    head_sha = "a" * 40
    monkeypatch.setattr(pr_review, "fetch_pull_request", AsyncMock(side_effect=[
        {"head": {"sha": head_sha}}, {"head": {"sha": "b" * 40}},
    ]))
    publish = AsyncMock(return_value=123)
    monkeypatch.setattr(pr_review, "publish_inline_review_comment", publish)
    findings = [{
        "file": "calculator.py", "line": line, "category": "bug", "severity": "medium",
        "message": "Potential issue", "suggestion": "Fix the calculation",
    } for line in (2, 3)]

    asyncio.run(pr_review.publish_inline_findings(
        MagicMock(), "example", "demo", 1, head_sha,
        [("calculator.py", "@@ -0,0 +10,2 @@\n+first\n+second")],
        ReviewResult.model_validate({"findings": findings}),
    ))

    publish.assert_awaited_once()
    assert publish.call_args.kwargs["line"] == 10
