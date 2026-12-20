import hashlib
import hmac
import json

import httpx
import pytest
from fastapi.testclient import TestClient

import main
from main import app, verify_github_signature


client = TestClient(app)
TEST_SECRET = "reviewpilot-test-secret"


@pytest.fixture(autouse=True)
def configure_secret(monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", TEST_SECRET)


@pytest.fixture(autouse=True)
def github_requests(monkeypatch):
    requests = []

    def handle_request(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.method == "POST":
            return httpx.Response(201, json={"id": 123})

        return httpx.Response(200, json=[{"filename": "dice_roller.py"}])

    def create_mock_client():
        return httpx.AsyncClient(
            base_url="https://api.github.com",
            headers={"Authorization": "Bearer test-token"},
            transport=httpx.MockTransport(handle_request),
        )

    monkeypatch.setattr(main, "create_github_client", create_mock_client)
    return requests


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
