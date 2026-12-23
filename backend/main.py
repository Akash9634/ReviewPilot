import hashlib
import hmac
import json
import os

import httpx
from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field, ValidationError

from github_client import (
    create_github_client,
    fetch_pull_request_files,
    publish_pull_request_comment,
)
from pr_review import is_authorized_repository, review_and_publish_summary

app = FastAPI()


class ReviewRequest(BaseModel):
    repository: str = Field(min_length=1)
    pull_request_number: int = Field(gt=0, strict=True)


class WebhookRepository(BaseModel):
    full_name: str = Field(pattern=r"^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$")


class WebhookHead(BaseModel):
    sha: str = Field(pattern=r"^[0-9a-fA-F]{40}$")


class WebhookPullRequest(BaseModel):
    head: WebhookHead | None = None


class PullRequestWebhook(BaseModel):
    action: str = Field(min_length=1)
    number: int = Field(gt=0, strict=True)
    repository: WebhookRepository
    pull_request: WebhookPullRequest | None = None


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "ReviewPilot API"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/reviews/validate")
def validate_review_request(review: ReviewRequest) -> ReviewRequest:
    return review


def verify_github_signature(body: bytes, signature: str | None) -> None:
    secret = os.getenv("GITHUB_WEBHOOK_SECRET")
    if not secret:
        raise HTTPException(status_code=503, detail="Webhook secret is not configured")

    if not signature:
        raise HTTPException(status_code=403, detail="Missing webhook signature")

    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    expected_signature = f"sha256={digest}"

    if not hmac.compare_digest(expected_signature.encode("ascii"), signature.encode("utf-8")):
        raise HTTPException(status_code=403, detail="Invalid webhook signature")


@app.post("/webhooks/github")
async def receive_github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    github_event: str = Header(alias="X-GitHub-Event", min_length=1),
    signature: str | None = Header(default=None, alias="X-Hub-Signature-256"),
) -> dict[str, str | int]:
    body = await request.body()
    verify_github_signature(body, signature)

    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(status_code=422, detail="Invalid JSON payload")

    if not isinstance(payload, dict):
        raise HTTPException(status_code=422, detail="Invalid JSON payload")

    if github_event == "ping":
        return {"status": "received", "event": github_event}

    if github_event != "pull_request":
        return {"status": "ignored", "event": github_event}

    try:
        event = PullRequestWebhook.model_validate(payload)
    except ValidationError:
        raise HTTPException(status_code=422, detail="Invalid pull request payload")

    result: dict[str, str | int] = {
        "status": "received",
        "event": github_event,
        "action": event.action,
        "repository": event.repository.full_name,
        "pull_request_number": event.number,
    }

    if event.action not in {"opened", "synchronize", "reopened"}:
        result["status"] = "ignored"
        return result

    owner, repo = event.repository.full_name.split("/", 1)
    if repo in {".", ".."}:
        raise HTTPException(status_code=422, detail="Invalid pull request repository")

    async with create_github_client() as github_client:
        if is_authorized_repository(event.repository.full_name) and "Authorization" in github_client.headers:
            head = event.pull_request.head if event.pull_request else None
            if head is None:
                result["comment_status"] = "skipped_missing_head"
                return result
            result["head_sha"] = head.sha
            background_tasks.add_task(review_and_publish_summary, owner, repo, event.number, head.sha)
            result["comment_status"] = "scheduled"
            return result

        try:
            changed_files = await fetch_pull_request_files(
                github_client, owner, repo, event.number
            )
        except (httpx.HTTPError, ValueError):
            raise HTTPException(status_code=502, detail="Unable to fetch changed files from GitHub")

        result["changed_file_count"] = len(changed_files)

        if "Authorization" not in github_client.headers:
            result["comment_status"] = "skipped_no_token"
            return result

        comment_body = (
            "## ReviewPilot\n\n"
            "Pull request received successfully.\n\n"
            f"Changed files detected: **{len(changed_files)}**."
        )

        try:
            comment_id = await publish_pull_request_comment(
                github_client, owner, repo, event.number, comment_body
            )
        except (httpx.HTTPError, ValueError):
            raise HTTPException(status_code=502, detail="Unable to publish pull request comment")

        result["comment_status"] = "published"
        result["comment_id"] = comment_id

    return result
