import os
from typing import Any
from urllib.parse import quote

import httpx


def create_github_client() -> httpx.AsyncClient:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token:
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
