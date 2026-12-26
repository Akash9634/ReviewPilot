import os
import re
from typing import Any
from urllib.parse import quote

import httpx


MAX_SOURCE_BYTES = 256 * 1024


def create_github_client() -> httpx.AsyncClient:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token and token != "replace_with_github_token":
        headers["Authorization"] = f"Bearer {token}"

    return httpx.AsyncClient(
        base_url="https://api.github.com",
        headers=headers,
        timeout=10.0,
    )


def _pull_request_path(owner: str, repo: str, pull_number: int) -> str:
    return f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/pulls/{pull_number}"


async def fetch_pull_request(
    client: httpx.AsyncClient, owner: str, repo: str, pull_number: int
) -> dict[str, Any]:
    response = await client.get(_pull_request_path(owner, repo, pull_number))
    response.raise_for_status()
    return response.json()


async def fetch_pull_request_files(
    client: httpx.AsyncClient, owner: str, repo: str, pull_number: int
) -> list[dict[str, Any]]:
    path = f"{_pull_request_path(owner, repo, pull_number)}/files"
    files: list[dict[str, Any]] = []
    page = 1

    while True:
        response = await client.get(path, params={"per_page": 100, "page": page})
        response.raise_for_status()
        files.extend(response.json())

        if "next" not in response.links:
            return files

        page += 1


async def fetch_file_blob(
    client: httpx.AsyncClient, owner: str, repo: str, blob_sha: str,
) -> bytes:
    if not re.fullmatch(r"[0-9a-fA-F]{40}", blob_sha):
        raise ValueError("Invalid GitHub blob SHA")

    path = f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/git/blobs/{blob_sha}"
    contents = bytearray()
    async with client.stream("GET", path, headers={"Accept": "application/vnd.github.raw+json"}) as response:
        response.raise_for_status()
        async for chunk in response.aiter_bytes(chunk_size=16 * 1024):
            if len(contents) + len(chunk) > MAX_SOURCE_BYTES:
                raise ValueError("GitHub source file exceeds the size limit")
            contents.extend(chunk)

    return bytes(contents)


async def publish_pull_request_comment(
    client: httpx.AsyncClient, owner: str, repo: str, pull_number: int, body: str
) -> int:
    path = f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/issues/{pull_number}/comments"
    response = await client.post(path, json={"body": body})
    response.raise_for_status()

    comment = response.json()
    if not isinstance(comment, dict) or type(comment.get("id")) is not int:
        raise ValueError("GitHub did not return a comment ID")

    return comment["id"]


async def publish_inline_review_comment(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
    pull_number: int,
    *,
    commit_id: str,
    file: str,
    line: int,
    body: str,
) -> int:
    path = f"{_pull_request_path(owner, repo, pull_number)}/comments"
    response = await client.post(path, json={
        "body": body,
        "commit_id": commit_id,
        "path": file,
        "line": line,
        "side": "RIGHT",
    })
    response.raise_for_status()

    comment = response.json()
    if not isinstance(comment, dict) or type(comment.get("id")) is not int:
        raise ValueError("GitHub did not return an inline comment ID")

    return comment["id"]
