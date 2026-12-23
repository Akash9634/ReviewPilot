import asyncio
import json

import httpx
import pytest

from github_client import (
    create_github_client,
    fetch_pull_request,
    fetch_pull_request_files,
    publish_inline_review_comment,
)


@pytest.mark.parametrize(
    ("token", "expected_authorization"),
    [
        ("", None),
        ("replace_with_github_token", None),
        ("test-token", "Bearer test-token"),
    ],
)
def test_create_github_client_uses_configured_token(monkeypatch, token, expected_authorization):
    monkeypatch.setenv("GITHUB_TOKEN", token)

    async def check():
        async with create_github_client() as client:
            assert client.headers.get("Authorization") == expected_authorization

    asyncio.run(check())


def test_fetch_pull_request_returns_details():
    details = {"number": 1, "title": "Add sample code", "head": {"sha": "abc123"}}

    def handle_request(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/repos/example/demo/pulls/1"
        return httpx.Response(200, json=details)

    async def fetch():
        async with httpx.AsyncClient(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handle_request),
        ) as client:
            return await fetch_pull_request(client, "example", "demo", 1)

    assert asyncio.run(fetch()) == details


def test_fetch_pull_request_files_returns_all_pages():
    requested_pages = []
    first_file = {"filename": "dice_roller.py", "status": "added"}
    second_file = {"filename": "README.md", "status": "modified"}

    def handle_request(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/repos/example/demo/pulls/1/files"
        assert request.url.params["per_page"] == "100"
        page = request.url.params["page"]
        requested_pages.append(page)

        if page == "1":
            return httpx.Response(
                200,
                json=[first_file],
                headers={
                    "Link": '<https://api.github.com/repos/example/demo/pulls/1/files?per_page=100&page=2>; rel="next"'
                },
            )

        assert page == "2"
        return httpx.Response(200, json=[second_file])

    async def fetch():
        async with httpx.AsyncClient(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handle_request),
        ) as client:
            return await fetch_pull_request_files(client, "example", "demo", 1)

    assert asyncio.run(fetch()) == [first_file, second_file]
    assert requested_pages == ["1", "2"]


@pytest.mark.parametrize("fetch_pull_data", [fetch_pull_request, fetch_pull_request_files])
def test_fetch_pull_data_raises_for_github_error(fetch_pull_data):
    def handle_request(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"message": "Not Found"})

    async def fetch():
        async with httpx.AsyncClient(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handle_request),
        ) as client:
            return await fetch_pull_data(client, "example", "demo", 1)

    with pytest.raises(httpx.HTTPStatusError) as error:
        asyncio.run(fetch())

    assert error.value.response.status_code == 404


def test_publish_inline_review_comment_sends_file_line_and_commit():
    sha = "a" * 40

    def handle_request(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/repos/example/demo/pulls/1/comments"
        assert json.loads(request.content) == {
            "body": "Potential bug",
            "commit_id": sha,
            "path": "calculator.py",
            "line": 11,
            "side": "RIGHT",
        }
        return httpx.Response(201, json={"id": 456})

    async def publish():
        async with httpx.AsyncClient(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handle_request),
        ) as client:
            return await publish_inline_review_comment(
                client, "example", "demo", 1, commit_id=sha,
                file="calculator.py", line=11, body="Potential bug",
            )

    assert asyncio.run(publish()) == 456
