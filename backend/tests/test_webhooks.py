import hashlib
import hmac
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest
from fastapi.testclient import TestClient

import main
import pr_review
import pr_security
import ai_review
from main import app, verify_github_signature
from review_models import ReviewResult
from secret_redaction import parse_gitleaks_locations
from semgrep_results import parse_semgrep_results


client = TestClient(app)
TEST_SECRET = "reviewpilot-test-secret"
TEST_HEAD = "a" * 40
TEST_BLOB = "c" * 40
SYNTHETIC_CREDENTIAL = "dummy-secret"
TEST_PATCH = '@@ -10,2 +10,2 @@\n total = 0\n-password = "old"\n+password = "dummy-secret"'
TEST_SOURCE = b'import logging\n\ndef report(api_key):\n    logging.info("API key %s", api_key)\n'


@pytest.fixture(autouse=True)
def configure_secret(monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", TEST_SECRET)
    monkeypatch.delenv("AI_REVIEW_REPOSITORIES", raising=False)


@pytest.fixture(autouse=True)
def github_requests(monkeypatch, request):
    requests = []
    changed_file = {"filename": "dice_roller.py", "patch": TEST_PATCH}
    if getattr(request, "param", False):
        changed_file["sha"] = TEST_BLOB

    def handle_request(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.method == "POST":
            return httpx.Response(201, json={"id": 123})

        if request.url.path.endswith("/pulls/1"):
            return httpx.Response(200, json={"head": {"sha": TEST_HEAD}})

        if request.url.path.endswith(f"/git/blobs/{TEST_BLOB}"):
            return httpx.Response(200, content=TEST_SOURCE)

        return httpx.Response(200, json=[changed_file])

    def create_mock_client():
        return httpx.AsyncClient(
            base_url="https://api.github.com",
            headers={"Authorization": "Bearer test-token"},
            transport=httpx.MockTransport(handle_request),
        )

    monkeypatch.setattr(main, "create_github_client", create_mock_client)
    monkeypatch.setattr(pr_review, "create_github_client", create_mock_client)
    monkeypatch.setattr(pr_security, "scan_code_locations", lambda patch: [])
    return requests


@pytest.fixture
def gemini_sdk(monkeypatch):
    client_factory = MagicMock()
    async_client = client_factory.return_value.aio.__aenter__.return_value
    async_client.interactions.create = AsyncMock()
    monkeypatch.setattr(ai_review.genai, "Client", client_factory)
    monkeypatch.setattr(ai_review, "scan_and_redact_code", lambda code, *, is_patch: code)
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    return client_factory, async_client.interactions.create


def sign(body: bytes) -> str:
    digest = hmac.new(TEST_SECRET.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def post_webhook(event: str, payload: dict):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return client.post(
        "/webhooks/github",
        headers={
            "X-GitHub-Event": event,
            "X-Hub-Signature-256": sign(body),
            "Content-Type": "application/json",
        },
        content=body,
    )


def test_full_ai_review_pipeline_with_mocked_external_responses(gemini_sdk, github_requests):
    client_factory, create_interaction = gemini_sdk
    create_interaction.return_value = SimpleNamespace(output_text=json.dumps({"findings": [{
        "file": "dice_roller.py",
        "line": 4,
        "category": "security",
        "severity": "high",
        "message": "Potential hardcoded credential",
        "suggestion": "Read credentials from the environment",
    }]}))

    response = post_webhook("pull_request", {
        "action": "synchronize",
        "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    client_factory.assert_called_once_with(api_key="test-api-key")
    create_interaction.assert_awaited_once()
    request = create_interaction.call_args.kwargs
    assert request["model"] == "gemini-3.5-flash-lite"
    assert request["system_instruction"] == ai_review.REVIEW_INSTRUCTIONS
    assert request["store"] is False
    assert request["response_format"]["mime_type"] == "application/json"
    assert request["response_format"]["schema"] == ReviewResult.model_json_schema()
    submitted = json.loads(request["input"])
    assert submitted == {
        "file": "dice_roller.py",
        "code": '@@ -10,2 +10,2 @@\n total = 0\n-password = "[REDACTED]"\n+password = "[REDACTED]"',
    }
    client_factory.return_value.aio.__aexit__.assert_awaited_once()

    comments = [request for request in github_requests if request.method == "POST"]
    assert len(comments) == 2
    summary, inline = [json.loads(comment.content) for comment in comments]
    assert f"Reviewed commit: `{TEST_HEAD}`" in summary["body"]
    assert "High: 1" in summary["body"]
    assert "Read credentials from the environment" in summary["body"]
    assert inline["commit_id"] == TEST_HEAD
    assert inline["path"] == "dice_roller.py"
    assert inline["line"] == 11
    assert inline["side"] == "RIGHT"
    assert "dummy-secret" not in summary["body"]
    assert "dummy-secret" not in inline["body"]


@pytest.mark.parametrize("github_requests", [True], indirect=True)
@pytest.mark.parametrize("failed_tool", [None, "gitleaks", "semgrep", "gemini"])
def test_consolidated_report_includes_tool_status_and_safe_findings(
    monkeypatch, gemini_sdk, github_requests, failed_tool,
):
    client_factory, create_interaction = gemini_sdk
    create_interaction.return_value = SimpleNamespace(output_text=json.dumps({"findings": [{
        "file": "dice_roller.py", "line": 4, "category": "bug", "severity": "low",
        "message": "Check the fallback", "suggestion": "Supply a default value",
    }]}))
    if failed_tool == "gemini":
        create_interaction.side_effect = RuntimeError("private provider error")

    def scan_patch(patch):
        assert SYNTHETIC_CREDENTIAL in patch
        if failed_tool == "gitleaks":
            raise RuntimeError("private scanner error")
        return parse_gitleaks_locations(json.dumps([{
            "File": "", "StartLine": 4, "EndLine": 4, "RuleID": "generic-api-key",
            "Secret": SYNTHETIC_CREDENTIAL,
        }]))

    def scan_source(sources):
        assert sources == {"dice_roller.py": TEST_SOURCE}
        if failed_tool == "semgrep":
            raise RuntimeError("private scanner error")
        return parse_semgrep_results('''{"results":[{
            "check_id":"avoid-api-key-logging", "path":"dice_roller.py", "start":{"line":4},
            "extra":{"severity":"WARNING", "message":"Avoid logging API keys"}
        }], "errors":[]}''')

    monkeypatch.setattr(pr_security, "scan_code_locations", scan_patch)
    monkeypatch.setattr(pr_security, "scan_python_sources", scan_source)

    response = post_webhook("pull_request", {
        "action": "opened", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    blob_request, = [request for request in github_requests if "/git/blobs/" in request.url.path]
    assert blob_request.url.path.endswith(f"/git/blobs/{TEST_BLOB}")
    assert blob_request.headers["Accept"] == "application/vnd.github.raw+json"
    summary_request, = [
        request for request in github_requests
        if request.method == "POST" and request.url.path.endswith("/issues/1/comments")
    ]
    report = json.loads(summary_request.content)["body"]
    assert "## ReviewPilot PR Report" in report
    assert f"Reviewed commit: `{TEST_HEAD}`" in report
    assert SYNTHETIC_CREDENTIAL not in report
    assert "private " not in report
    assert f"- Gitleaks: **{'failed' if failed_tool == 'gitleaks' else 'completed'}**" in report
    assert f"- Semgrep: **{'failed' if failed_tool == 'semgrep' else 'completed'}**" in report
    assert ("generic-api-key" in report) == (failed_tool != "gitleaks")
    assert ("avoid-api-key-logging" in report) == (failed_tool != "semgrep")
    assert ("Check the fallback" in report) == (failed_tool not in {"gemini", "gitleaks"})
    if failed_tool == "gitleaks":
        assert "- Gemini: **skipped**" in report
        client_factory.assert_not_called()
    else:
        assert f"- Gemini: **{'failed' if failed_tool == 'gemini' else 'completed'}**" in report
        submitted = json.loads(create_interaction.call_args.kwargs["input"])["code"]
        assert submitted.endswith("+[REDACTED]")
        assert SYNTHETIC_CREDENTIAL not in submitted


@pytest.mark.parametrize("output_text, expected_summary", [
    ('{"findings": []}', "Gemini reported no findings"),
    ("invalid JSON with dummy-sensitive-content", "AI review could not be completed"),
    ('{"findings": [null]}', "AI review could not be completed"),
    (None, "AI review could not be completed"),
])
def test_full_ai_review_pipeline_handles_provider_responses(
    gemini_sdk, github_requests, output_text, expected_summary
):
    client_factory, create_interaction = gemini_sdk
    create_interaction.return_value = SimpleNamespace(output_text=output_text)

    response = post_webhook("pull_request", {
        "action": "synchronize",
        "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    create_interaction.assert_awaited_once()
    client_factory.return_value.aio.__aexit__.assert_awaited_once()
    comments = [request for request in github_requests if request.method == "POST"]
    assert len(comments) == 1
    assert comments[0].url.path == "/repos/example/ReviewPilot-Demo-App/issues/1/comments"
    body = json.loads(comments[0].content)["body"]
    assert expected_summary in body
    assert TEST_HEAD in body
    assert "dummy-sensitive-content" not in body


def test_full_ai_review_pipeline_handles_provider_timeout(gemini_sdk, github_requests):
    client_factory, create_interaction = gemini_sdk
    create_interaction.side_effect = TimeoutError("Provider request timed out")

    response = post_webhook("pull_request", {
        "action": "opened", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    create_interaction.assert_awaited_once()
    client_factory.return_value.aio.__aexit__.assert_awaited_once()
    comments = [request for request in github_requests if request.method == "POST"]
    assert len(comments) == 1
    body = json.loads(comments[0].content)["body"]
    assert "AI review could not be completed" in body
    assert f"Reviewed commit: `{TEST_HEAD}`" in body
    assert "Provider request timed out" not in body


def test_full_ai_review_pipeline_does_not_call_gemini_for_stale_event(gemini_sdk, github_requests):
    client_factory, create_interaction = gemini_sdk

    response = post_webhook("pull_request", {
        "action": "synchronize", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": "b" * 40}},
    })

    assert response.status_code == 200
    assert [request.method for request in github_requests] == ["GET"]
    client_factory.assert_not_called()
    create_interaction.assert_not_awaited()


@pytest.mark.parametrize("action", ["opened", "synchronize", "reopened"])
def test_webhook_receives_pull_request_event(action, github_requests):
    response = post_webhook(
        "pull_request",
        {
            "action": action,
            "number": 1,
            "repository": {"full_name": "example/ReviewPilot-Demo-App"},
            "pull_request": {"title": "Add sample code"},
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "received",
        "event": "pull_request",
        "action": action,
        "repository": "example/ReviewPilot-Demo-App",
        "pull_request_number": 1,
        "changed_file_count": 1,
        "comment_status": "published",
        "comment_id": 123,
    }

    assert len(github_requests) == 2
    assert github_requests[0].method == "GET"
    assert github_requests[0].url.path == "/repos/example/ReviewPilot-Demo-App/pulls/1/files"
    comment_request = github_requests[1]
    assert comment_request.method == "POST"
    assert comment_request.url.path == "/repos/example/ReviewPilot-Demo-App/issues/1/comments"
    assert comment_request.headers["Authorization"] == "Bearer test-token"
    assert json.loads(comment_request.content) == {
        "body": "## ReviewPilot\n\nPull request received successfully.\n\nChanged files detected: **1**."
    }


def test_authorized_webhook_reviews_sanitized_patch_and_publishes_summary(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    review = AsyncMock(return_value=ReviewResult.model_validate({"findings": [{
        "file": "dice_roller.py",
        "line": 4,
        "category": "security",
        "severity": "high",
        "message": "Hardcoded credential",
        "suggestion": "Use an environment variable",
    }]}))
    monkeypatch.setattr(pr_review, "review_code", review)

    response = post_webhook("pull_request", {
        "action": "synchronize",
        "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    assert response.json()["head_sha"] == TEST_HEAD
    review.assert_awaited_once_with(
        '@@ -10,2 +10,2 @@\n total = 0\n-password = "[REDACTED]"\n+password = "[REDACTED]"',
        file="dice_roller.py",
        is_patch=True,
    )
    assert [request.method for request in github_requests] == ["GET", "GET", "GET", "GET", "POST", "GET", "POST"]
    assert github_requests[4].url.path == "/repos/example/ReviewPilot-Demo-App/issues/1/comments"
    body = json.loads(github_requests[4].content)["body"]
    assert "ReviewPilot PR Report" in body
    assert f"Reviewed commit: `{TEST_HEAD}`" in body
    assert "Potential findings: 1" in body
    assert "High: 1" in body
    assert "security" in body
    assert "Use an environment variable" in body
    assert "dummy-secret" not in body


def test_authorized_webhook_posts_inline_comment_for_valid_changed_line(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    finding = {
        "file": "dice_roller.py",
        "line": 4,
        "category": "security",
        "severity": "high",
        "message": "Hardcoded credential",
        "suggestion": "Use an environment variable",
    }
    findings = [
        finding,
        {**finding, "line": 1},
        {**finding, "line": 2},
        {**finding, "line": 3},
        {**finding, "line": 50},
        {**finding, "file": "unreviewed.py"},
    ]
    monkeypatch.setattr(pr_review, "review_code", AsyncMock(
        return_value=ReviewResult.model_validate({"findings": findings})
    ))

    response = post_webhook("pull_request", {
        "action": "synchronize",
        "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    assert [request.method for request in github_requests] == ["GET", "GET", "GET", "GET", "POST", "GET", "POST"]
    summary = json.loads(github_requests[4].content)["body"]
    assert "Potential findings: 5" in summary
    assert github_requests[-1].url.path == "/repos/example/ReviewPilot-Demo-App/pulls/1/comments"
    inline = json.loads(github_requests[-1].content)
    assert inline["commit_id"] == TEST_HEAD
    assert inline["path"] == "dice_roller.py"
    assert inline["line"] == 11
    assert inline["side"] == "RIGHT"
    assert "Hardcoded credential" in inline["body"]
    assert "Use an environment variable" in inline["body"]


def test_stale_webhook_head_skips_review_before_fetch(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    review = AsyncMock(return_value=ReviewResult.model_validate({
        "findings": [{
            "file": "dice_roller.py", "line": 4, "category": "bug", "severity": "medium",
            "message": "Potential bug", "suggestion": "Correct the expression",
        }]
    }))
    monkeypatch.setattr(pr_review, "review_code", review)

    response = post_webhook("pull_request", {
        "action": "synchronize", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": "b" * 40}},
    })

    assert response.status_code == 200
    assert [request.method for request in github_requests] == ["GET"]
    review.assert_not_awaited()


@pytest.mark.parametrize("head_sequence, reviewed", [
    ([TEST_HEAD, "b" * 40], False),
    ([TEST_HEAD, TEST_HEAD, "b" * 40], True),
])
def test_commit_change_prevents_outdated_review_publication(
    monkeypatch, github_requests, head_sequence, reviewed
):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    heads = AsyncMock(side_effect=[{"head": {"sha": sha}} for sha in head_sequence])
    monkeypatch.setattr(pr_review, "fetch_pull_request", heads)
    review = AsyncMock(return_value=ReviewResult(findings=[]))
    monkeypatch.setattr(pr_review, "review_code", review)

    response = post_webhook("pull_request", {
        "action": "synchronize", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    assert heads.await_count == len(head_sequence)
    assert review.await_count == int(reviewed)
    assert [request.method for request in github_requests] == ["GET"]


def test_authorized_webhook_without_head_does_not_schedule_review(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    review = AsyncMock()
    monkeypatch.setattr(pr_review, "review_code", review)

    response = post_webhook("pull_request", {
        "action": "synchronize", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "skipped_missing_head"
    assert github_requests == []
    review.assert_not_awaited()


def test_failed_head_lookup_prevents_ai_review(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    request = httpx.Request("GET", "https://api.github.com/repos/example/demo/pulls/1")
    monkeypatch.setattr(pr_review, "fetch_pull_request", AsyncMock(side_effect=httpx.ConnectError(
        "Connection failed", request=request,
    )))
    review = AsyncMock()
    monkeypatch.setattr(pr_review, "review_code", review)

    response = post_webhook("pull_request", {
        "action": "synchronize", "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    assert github_requests == []
    review.assert_not_awaited()


def test_authorized_webhook_reports_failed_ai_review(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/ReviewPilot-Demo-App")
    monkeypatch.setattr(pr_review, "review_code", AsyncMock(side_effect=RuntimeError("private details")))

    response = post_webhook("pull_request", {
        "action": "opened",
        "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        "pull_request": {"head": {"sha": TEST_HEAD}},
    })

    assert response.status_code == 200
    assert response.json()["comment_status"] == "scheduled"
    body = json.loads(github_requests[-1].content)["body"]
    assert "AI review could not be completed" in body
    assert f"Reviewed commit: `{TEST_HEAD}`" in body
    assert "private details" not in body
    assert "no findings" not in body


def test_unauthorized_webhook_preserves_count_comment_without_ai(monkeypatch, github_requests):
    monkeypatch.setenv("AI_REVIEW_REPOSITORIES", "example/other")
    review = AsyncMock()
    monkeypatch.setattr(pr_review, "review_code", review)

    response = post_webhook("pull_request", {
        "action": "opened",
        "number": 1,
        "repository": {"full_name": "example/ReviewPilot-Demo-App"},
    })

    assert response.json()["comment_status"] == "published"
    review.assert_not_awaited()
    assert "Changed files detected: **1**" in json.loads(github_requests[1].content)["body"]


def test_webhook_ignores_closed_pull_request(github_requests):
    response = post_webhook(
        "pull_request",
        {
            "action": "closed",
            "number": 1,
            "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ignored"
    assert github_requests == []


def test_webhook_returns_bad_gateway_when_github_fails(monkeypatch):
    def handle_request(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"message": "Access denied"})

    def create_mock_client():
        return httpx.AsyncClient(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handle_request),
        )

    monkeypatch.setattr(main, "create_github_client", create_mock_client)
    response = post_webhook(
        "pull_request",
        {
            "action": "opened",
            "number": 1,
            "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        },
    )

    assert response.status_code == 502
    assert response.json() == {"detail": "Unable to fetch changed files from GitHub"}


def test_webhook_reports_comment_failure(monkeypatch):
    requests = []

    def handle_request(request: httpx.Request) -> httpx.Response:
        requests.append(request.method)
        if request.method == "GET":
            return httpx.Response(200, json=[{"filename": "dice_roller.py"}])
        return httpx.Response(403, json={"message": "Access denied"})

    def create_mock_client():
        return httpx.AsyncClient(
            base_url="https://api.github.com",
            headers={"Authorization": "Bearer test-token"},
            transport=httpx.MockTransport(handle_request),
        )

    monkeypatch.setattr(main, "create_github_client", create_mock_client)
    response = post_webhook(
        "pull_request",
        {
            "action": "opened",
            "number": 1,
            "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        },
    )

    assert response.status_code == 502
    assert response.json() == {"detail": "Unable to publish pull request comment"}
    assert requests == ["GET", "POST"]


def test_webhook_can_fetch_public_files_without_token(monkeypatch):
    requests = []

    def handle_request(request: httpx.Request) -> httpx.Response:
        requests.append(request.method)
        return httpx.Response(200, json=[{"filename": "dice_roller.py"}])

    def create_mock_client():
        return httpx.AsyncClient(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handle_request),
        )

    monkeypatch.setattr(main, "create_github_client", create_mock_client)
    response = post_webhook(
        "pull_request",
        {
            "action": "opened",
            "number": 1,
            "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        },
    )

    assert response.status_code == 200
    assert response.json()["changed_file_count"] == 1
    assert response.json()["comment_status"] == "skipped_no_token"
    assert requests == ["GET"]


@pytest.mark.parametrize("repository", ["invalid", "example/../other", "example/.."])
def test_webhook_rejects_invalid_repository(repository, github_requests):
    response = post_webhook(
        "pull_request",
        {
            "action": "opened",
            "number": 1,
            "repository": {"full_name": repository},
        },
    )

    assert response.status_code == 422
    assert github_requests == []


def test_webhook_receives_ping(github_requests):
    response = post_webhook("ping", {"zen": "Keep it simple. 😀"})

    assert response.status_code == 200
    assert response.json() == {"status": "received", "event": "ping"}
    assert github_requests == []


def test_webhook_ignores_other_events(github_requests):
    response = post_webhook("push", {})

    assert response.status_code == 200
    assert response.json() == {"status": "ignored", "event": "push"}
    assert github_requests == []


def test_webhook_rejects_missing_event_header():
    response = client.post("/webhooks/github", json={})

    assert response.status_code == 422


def test_webhook_rejects_invalid_pull_request_payload():
    response = post_webhook(
        "pull_request",
        {
            "action": "opened",
            "number": 0,
            "repository": {"full_name": "example/ReviewPilot-Demo-App"},
        },
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid pull request payload"}


def test_webhook_rejects_missing_signature():
    response = client.post(
        "/webhooks/github",
        headers={"X-GitHub-Event": "ping"},
        json={},
    )

    assert response.status_code == 403


def test_webhook_rejects_invalid_signature():
    response = client.post(
        "/webhooks/github",
        headers={"X-GitHub-Event": "push", "X-Hub-Signature-256": "sha256=invalid"},
        json={},
    )

    assert response.status_code == 403


def test_webhook_rejects_tampered_payload(github_requests):
    original_body = b'{"number": 1}'
    response = client.post(
        "/webhooks/github",
        headers={"X-GitHub-Event": "pull_request", "X-Hub-Signature-256": sign(original_body)},
        content=b'{"number": 2}',
    )

    assert response.status_code == 403
    assert github_requests == []


def test_webhook_rejects_missing_secret(monkeypatch):
    monkeypatch.delenv("GITHUB_WEBHOOK_SECRET")
    response = post_webhook("ping", {})

    assert response.status_code == 503


def test_webhook_rejects_signed_invalid_json():
    body = b"invalid JSON"
    response = client.post(
        "/webhooks/github",
        headers={"X-GitHub-Event": "ping", "X-Hub-Signature-256": sign(body)},
        content=body,
    )

    assert response.status_code == 422


def test_signature_matches_github_documentation_example(monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", "It's a Secret to Everybody")
    signature = "sha256=757107ea0eb2509fc211221cce984b8a37570b6d7586c22c46f4379c8b043e17"

    verify_github_signature(b"Hello, World!", signature)
