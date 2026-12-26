import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

import ai_review
from ai_review import review_code
from review_models import FindingCategory, FindingSeverity, ReviewResult


@pytest.fixture
def gemini_client(monkeypatch):
    client_factory = MagicMock()
    async_client = client_factory.return_value.aio.__aenter__.return_value
    async_client.interactions.create = AsyncMock(
        return_value=SimpleNamespace(output_text=json.dumps({
            "findings": [{
                "file": "calculator.py",
                "line": 2,
                "category": "bug",
                "severity": "high",
                "message": "Possible division by zero",
                "suggestion": "Validate the divisor before division",
            }]
        }))
    )
    monkeypatch.setattr(ai_review.genai, "Client", client_factory)
    monkeypatch.setattr(ai_review, "scan_and_redact_code", lambda code, *, is_patch: code)
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    return client_factory, async_client


def test_review_code_sends_async_request_and_returns_structured_result(gemini_client):
    client_factory, async_client = gemini_client
    code = "def divide(a, b):\n    return a / b"

    result = asyncio.run(review_code(code, file="calculator.py"))

    assert isinstance(result, ReviewResult)
    assert result.findings[0].message == "Possible division by zero"
    assert result.findings[0].file == "calculator.py"
    assert result.findings[0].line == 2
    assert result.findings[0].category == FindingCategory.BUG
    assert result.findings[0].severity == FindingSeverity.HIGH
    assert result.findings[0].suggestion == "Validate the divisor before division"
    client_factory.assert_called_once_with(api_key="test-api-key")
    async_client.interactions.create.assert_awaited_once_with(
        model="gemini-helium",
        system_instruction=ai_review.REVIEW_INSTRUCTIONS,
        input=json.dumps({"file": "calculator.py", "code": code}),
        store=False,
        generation_config={"max_output_tokens": 1024},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": ReviewResult.model_json_schema(),
        },
    )
    client_factory.return_value.aio.__aexit__.assert_awaited_once()


def test_review_instructions_define_every_category_and_severity():
    for category in FindingCategory:
        assert f"- {category.value}:" in ai_review.REVIEW_INSTRUCTIONS

    for severity in FindingSeverity:
        assert f"- {severity.value}:" in ai_review.REVIEW_INSTRUCTIONS


def test_review_code_uses_configured_model(monkeypatch, gemini_client):
    _, async_client = gemini_client
    monkeypatch.setenv("GEMINI_MODEL", "gemini-4-hydrogen")

    asyncio.run(review_code("print('hello')"))

    assert async_client.interactions.create.call_args.kwargs["model"] == "gemini-4-hydrogen"


@pytest.mark.parametrize("api_key", ["", "replace_with_gemini_api_key"])
def test_review_code_requires_api_key(monkeypatch, gemini_client, api_key):
    client_factory, _ = gemini_client
    monkeypatch.setenv("GEMINI_API_KEY", api_key)

    with pytest.raises(ValueError, match="Gemini API key is not configured"):
        asyncio.run(review_code("print('hello')"))

    client_factory.assert_not_called()


def test_review_code_rejects_empty_input(gemini_client):
    client_factory, _ = gemini_client

    with pytest.raises(ValueError, match="Code to review cannot be empty"):
        asyncio.run(review_code(" "))

    client_factory.assert_not_called()


def test_review_code_rejects_empty_response(gemini_client):
    _, async_client = gemini_client
    async_client.interactions.create.return_value = SimpleNamespace(output_text=None)

    with pytest.raises(RuntimeError, match="Gemini returned an empty review"):
        asyncio.run(review_code("print('hello')"))


def test_review_code_accepts_empty_findings(gemini_client):
    _, async_client = gemini_client
    async_client.interactions.create.return_value = SimpleNamespace(
        output_text='{"findings": []}'
    )

    result = asyncio.run(review_code("print('hello')"))

    assert result.findings == []
    submitted = json.loads(async_client.interactions.create.call_args.kwargs["input"])
    assert submitted == {"file": "snippet.py", "code": "print('hello')"}


@pytest.mark.parametrize("response", ["not JSON", "{}", '{"findings": [null]}'])
def test_review_code_rejects_invalid_response(gemini_client, response):
    _, async_client = gemini_client
    async_client.interactions.create.return_value = SimpleNamespace(output_text=response)

    with pytest.raises(RuntimeError, match="Gemini returned an invalid review response"):
        asyncio.run(review_code("print('hello')"))


def test_review_code_rejects_empty_file_name(gemini_client):
    client_factory, _ = gemini_client

    with pytest.raises(ValueError, match="Review file name cannot be empty"):
        asyncio.run(review_code("print('hello')", file=" "))

    client_factory.assert_not_called()


def test_review_code_scans_before_creating_gemini_client(monkeypatch, gemini_client):
    client_factory, async_client = gemini_client
    patch = "@@ -0,0 +1 @@\n+synthetic_sensitive_content"
    redacted = "@@ -0,0 +1 @@\n+[REDACTED]"

    def scan(code, *, is_patch):
        client_factory.assert_not_called()
        assert code == patch
        assert is_patch is True
        return redacted

    monkeypatch.setattr(ai_review, "scan_and_redact_code", scan)

    asyncio.run(review_code(patch, file="sample.py", is_patch=True))

    assert json.loads(async_client.interactions.create.call_args.kwargs["input"]) == {
        "file": "sample.py",
        "code": redacted,
    }


@pytest.mark.parametrize("error", [RuntimeError("Gitleaks scan failed"), ValueError("Invalid Gitleaks JSON report")])
def test_review_code_stops_on_scanner_failure(monkeypatch, gemini_client, error):
    client_factory, async_client = gemini_client
    scanner = MagicMock(side_effect=error)
    monkeypatch.setattr(ai_review, "scan_and_redact_code", scanner)

    with pytest.raises(type(error), match=str(error)):
        asyncio.run(review_code("print('hello')"))

    scanner.assert_called_once_with("print('hello')", is_patch=False)
    client_factory.assert_not_called()
    async_client.interactions.create.assert_not_awaited()
