# ReviewPilot

### AI-Powered Pull Request Review and Automated Quality Assurance Platform

**Project Status: Under Development**

## Overview

ReviewPilot is a developer productivity and software quality engineering platform designed to automate Pull Request reviews, security analysis and regression testing.

The platform aims to integrate directly with GitHub repositories, automatically detect Pull Request events, analyse changed code, identify potential bugs and security vulnerabilities, suggest code improvements and consolidate automated test results.

ReviewPilot combines AI-assisted code analysis with deterministic security scanning and actual automated test execution to improve software quality before code is merged.

## Problem Statement

Modern software development teams spend considerable effort on:

- Manual code reviews.
- Identifying security vulnerabilities.
- Detecting accidentally exposed credentials.
- Executing regression tests.
- Reviewing failed automation tests.
- Maintaining code quality.
- Preventing problematic code from being merged.

These activities often involve multiple independent tools.

ReviewPilot aims to consolidate their findings into a unified Pull Request quality report.

## Planned Features

### GitHub Integration

- Automatic Pull Request detection using webhooks.
- GitHub REST API integration.
- Changed file and code diff retrieval.
- Automated review comments.
- Commit-specific review tracking.

### AI-Powered Code Review

- Potential logical bug detection.
- Regression risk identification.
- Code improvement suggestions.
- Performance recommendations.
- Missing error handling detection.
- Missing test scenario identification.

### Security Analysis

- Hardcoded credential detection.
- Static security analysis.
- Potential vulnerability detection.
- Confidential information exposure detection.
- Dependency vulnerability scanning.

### Automated Testing

- Playwright browser automation.
- Pytest-based API automation.
- Regression test execution through GitHub Actions.
- Test execution reports.
- Failure screenshots and browser traces.

### Quality Gates

- Consolidated code review and test results.
- Configurable quality rules.
- GitHub quality check integration.
- Required check support before merging.

### Review Dashboard

- Pull Request review history.
- Security and code quality findings.
- Severity classification.
- UI and API test execution results.
- Review statistics.

## Proposed Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Application server | Uvicorn |
| Data validation | Pydantic |
| HTTP client | HTTPX |
| Frontend | React |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| UI automation | Python Playwright |
| Testing framework | Pytest |
| AI integration | Gemini API |
| Security analysis | Semgrep |
| Secret scanning | Gitleaks |
| Dependency scanning | OSV-Scanner |
| Code quality | Ruff |
| Repository integration | GitHub REST API and Webhooks |
| CI/CD | GitHub Actions |
| Containerization | Docker |

The technology stack may evolve during implementation.

## Planned Architecture

The working integration receives signed GitHub pull request events through a VS Code tunnel and fetches changed files for supported actions. For repositories explicitly authorized for AI review, FastAPI schedules a background task that runs local security checks, reviews redacted patches with Gemini, and publishes one consolidated summary. The backend tests cover this workflow with mocked GitHub and Gemini responses.

Developer creates or updates a Pull Request.

GitHub sends a webhook event to ReviewPilot.

The FastAPI backend validates the event and retrieves Pull Request information.

The review pipeline performs:

1. Secret detection and security scanning.
2. Authorized AI-powered code analysis.
3. Collection of configured automated test results.
4. Finding classification and deduplication.
5. Quality gate evaluation.

The final review report is published on GitHub and stored for dashboard visualization.

## Planned Project Structure

- backend/ — FastAPI application and backend tests.
- frontend/ — React dashboard.
- automation/ — ReviewPilot UI and API automation tests.
- docs/ — Architecture, setup and learning documentation.
- .github/workflows/ — CI/CD workflows.
- AGENTS.md — Development agent instructions.
- PLAN.md — Development roadmap and progress.
- README.md — Project documentation.

Directories will be introduced incrementally during development.

## Demo Application

The separate public repository `ReviewPilot-Demo-App` hosts the sample code and pull requests used to demonstrate ReviewPilot. The first test pull request adds `dice_roller.py` from `feature/sample-code` into `main`. [Demo PR #1](https://github.com/Akash9634/ReviewPilot-Demo-App/pull/1)

The demo is now a task management app with a React interface and FastAPI endpoints. Its own repository contains the HTTPX API tests, the Playwright smoke test, and the commands that produce JUnit reports and browser failure artifacts. The API suite has passed locally. The first Playwright run is pending. Day 6 will configure GitHub Actions to run these tests on the demo PR and connect the results to ReviewPilot.

Controlled Pull Requests will be used to demonstrate:

- Potential code bugs.
- Dummy exposed credentials.
- Potential security vulnerabilities.
- Broken UI functionality.
- API failures.
- Passing and failing quality checks.

## Getting Started

### Backend Python Environment

Use PowerShell from the ReviewPilot repository root (`C:\Users\akash\Desktop\ReviewPilot` in the original workspace). The environment setup was verified with Python 3.13.3.

```powershell
python -m venv .\backend\.venv
.\backend\.venv\Scripts\Activate.ps1
(Get-Command python).Source
python -m pip --version
```

Create the environment once and activate it in each new PowerShell session. The last two commands should show Python and pip paths inside `backend\.venv`.

In VS Code, open the Command Palette with `Ctrl+Shift+P`, choose **Python: Select Interpreter**, and select `backend\.venv\Scripts\python.exe`.

### Planned Prerequisites

- Python
- Git
- GitHub account
- Node.js and npm
- Docker
- PostgreSQL

Not all prerequisites are required for the initial development stage.

## Installation

### Backend Dependencies

From the ReviewPilot repository root in PowerShell, activate `backend/.venv` as shown above, then run:

```powershell
python -m pip install -r .\backend\requirements.txt
python -m pip show fastapi uvicorn httpx
python -m pip check
```

The `-r` flag tells pip to read the pinned versions from `backend/requirements.txt`, including HTTPX for outbound GitHub API requests and Google GenAI for Gemini requests. The package locations should be inside `backend\.venv\Lib\site-packages`, and the final command should report `No broken requirements found.`

### Other Components

Frontend installation instructions: Pending implementation.

Database configuration: Pending implementation.

### Semgrep for Local Security Scanning

Semgrep is a separate command-line tool for static security analysis. For local development, use a dedicated `.venv` in the repository root to keep its dependencies separate from `backend/.venv`. From the repository root in PowerShell, with the backend virtual environment already created, run:

```powershell
.\backend\.venv\Scripts\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install "semgrep==1.190.0"
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\semgrep.exe --version
```

The first command creates the environment, and pip installs the pinned Semgrep package and its dependencies there. `PYTHONUTF8` enables UTF-8 for Python in the current PowerShell session. The final command should report `1.190.0`. For automatic PR reports, the backend uses this CLI from the repository-root `.venv` or finds it on `PATH`. To use another installation, set `SEMGREP_EXECUTABLE` in the root `.env` to its full executable path. [Semgrep Quickstart](https://docs.semgrep.dev/getting-started/quickstart)

The backend can read Semgrep JSON reports as validated findings with `parse_semgrep_results()`. See the [manual scanner and parser walkthrough](docs/LEARNING.md#step-44--integrate-semgrep-scan-results).

### Gitleaks for Local Secret Scanning

Gitleaks is a standalone CLI for detecting likely credentials in files and Git history. From the repository root in PowerShell, use Winget to install the Windows binary:

```powershell
winget install --id Gitleaks.Gitleaks --exact --version 8.30.1 --source winget
```

The flags select the exact package ID and version from the Winget community source. Open a fresh PowerShell terminal to pick up the updated `PATH`, then run `gitleaks version`. It should report `8.30.1`. [Gitleaks Winget manifest](https://github.com/microsoft/winget-pkgs/tree/master/manifests/g/Gitleaks/Gitleaks/8.30.1)

Gitleaks must be available on `PATH` for AI review. Run `gitleaks version` in the same terminal you use to start the backend or the manual review script. ReviewPilot scans each snippet or patch locally before sending its code to Gemini, then replaces flagged lines with `[REDACTED]`. If Gitleaks is missing, times out, or cannot produce a usable report, that Gemini request is skipped. See the [scan and redaction walkthrough](docs/LEARNING.md#step-48--ensure-secret-scanning-precedes-external-ai-analysis).

### Local Dependency Scanning with OSV-Scanner

From the repository root in PowerShell, install the standalone OSV-Scanner executable and open a fresh terminal so it is available on `PATH`. [Official OSV-Scanner installation guide](https://google.github.io/osv-scanner/installation/#windows-winget)

```powershell
winget install --id Google.OSVScanner --exact --source winget
```

From the repository root in the fresh terminal, run:

```powershell
osv-scanner --version
.\scripts\check-dependencies.ps1
$LASTEXITCODE
```

The version command should show `2.x`. The local script asks OSV about the pinned package versions in `backend/requirements.txt` and `backend/requirements-dev.txt`. It uses `--no-resolve` to limit the check to the declared packages. A successful scan reports `0` for no known issues or `1` for findings. `127` means a general error and `128` means no packages were found. This check requires no running backend or PR. [OSV-Scanner return codes](https://google.github.io/osv-scanner/output/#return-codes)

### Local Python Linting with Ruff

Ruff is pinned in `backend/requirements-dev.txt`. After installing the development requirements, run these commands from the ReviewPilot repository root in PowerShell:

```powershell
.\backend\.venv\Scripts\ruff.exe --version
.\backend\.venv\Scripts\ruff.exe check --no-cache backend
```

Expect `ruff 0.17.8` and `All checks passed!`. `check` lints the backend source and tests, `--no-cache` skips cache writes, and `backend/ruff.toml` selects the initial rules for common Python errors such as unused imports and undefined names. [Ruff configuration reference](https://docs.astral.sh/ruff/configuration/)

### GitHub Environment Variables

The root `.env.example` documents settings for the GitHub integration. The outbound client in `backend/github_client.py` reads `GITHUB_TOKEN` from the process environment when it is created. With the variable unset, blank, or set to the example placeholder, the client omits the authorization header for public reads. `GITHUB_WEBHOOK_SECRET` is used to verify the signature of each incoming webhook.

Use `.env.example` as a reference for creating a local `.env` in the project root. Keep real credentials out of tracked files. Uvicorn can load the root file through its `--env-file` option using the installed `python-dotenv` dependency.

The GitHub client module also provides async functions to fetch PR details and changed files by repository and PR number. See the [Step 2.9 verification instructions](docs/LEARNING.md#step-29--fetch-pr-details-and-changed-files).

### Gemini Environment Variable

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey) and set `GEMINI_API_KEY` in the root `.env` file. The template contains a placeholder. Uvicorn's existing environment loading configuration makes the key available to the backend code.

The AI review service in `backend/ai_review.py` uses the `GEMINI_MODEL` setting, which defaults to `gemini-helium`. The service accepts a standalone code snippet and an optional file name, requests JSON matching the schema in `backend/review_models.py`, and validates the response into a `ReviewResult`.

### Manual AI Review of PR Changes

`backend/pr_review.py` prepares code patches from an explicitly authorized repository and applies basic sanitization before AI review. The `AI_REVIEW_REPOSITORIES` setting is a comma-separated list of GitHub repository names in `owner/repository` format. An empty setting denies all repositories. For the public demo, add `AI_REVIEW_REPOSITORIES=Akash9634/ReviewPilot-Demo-App` to the root `.env` when authorizing its code for Gemini analysis.

From `backend` in PowerShell with the virtual environment active, start the Python interactive interpreter with `python`. Then enter:

```python
import asyncio
from dotenv import load_dotenv
from pr_review import prepare_pull_request, review_prepared_patches

load_dotenv("../.env")
patches = asyncio.run(prepare_pull_request("Akash9634", "ReviewPilot-Demo-App", 1))
```

Inspect the prepared patches locally before submitting them manually. For the controlled public demo, `print(patches)` displays the preliminarily sanitized content. Basic pattern matching redacts common credential assignments, token formats, authentication headers and URL credentials. Sensitive filenames and private key blocks are omitted. When you submit the patches for review, Gitleaks scans the code locally and flagged lines are redacted before the Gemini request. Scan rules cover detectable credential patterns. Automatic AI review is intended for controlled, authorized demo code, and changes should be inspected before pushing them.

After checking that the prepared snapshot is suitable for Gemini, enter:

```python
result = asyncio.run(review_prepared_patches("Akash9634/ReviewPilot-Demo-App", patches))
print(result.model_dump_json(indent=2))
```

The result is a validated findings list. Line numbers refer to the submitted patch text at this stage.

### Automatic Consolidated PR Report

To test automatic AI review on the public demo repository, configure the root `.env` with `AI_REVIEW_REPOSITORIES=Akash9634/ReviewPilot-Demo-App` and `GEMINI_MODEL=gemini-3.5-flash-lite`. The Flash-Lite model returned a successful structured response during Step 3.9. Keep the GitHub token, webhook secret and Gemini key configured. The repository allowlist also enables automatic analysis for supported signed webhook deliveries.

From the `backend` directory in PowerShell with the virtual environment active, restart the server using `python -m uvicorn main:app --host 127.0.0.1 --port 8000 --env-file ../.env`. Keep the VS Code port forward active. Push a controlled change to the existing demo PR branch. The `synchronize` event should return HTTP 200 with `comment_status: "scheduled"` and `head_sha`. Check the PR conversation for **ReviewPilot PR Report** with the reviewed commit SHA and separate statuses for Gemini, Semgrep, and Gitleaks. A partial or failed check is labeled explicitly, and findings from other completed checks are still shown. Repositories outside the allowlist receive the count-only comment.

Gitleaks scans the available PR patches. Semgrep uses the bundled API-key logging rule against changed Python files fetched by their Git blob SHA. Each security check is limited to 20 files and 30 seconds. Semgrep scans source files up to 256 KiB, and its local rule can match existing lines in changed files. ReviewPilot excludes patches it couldn’t safely scan or redact from Gemini, then checks the final text again at the Gemini boundary. The AI review has a 120-second deadline, and the summary shows up to 30 findings with totals for all findings.

Keep the server running until the summary is published. The background task checks the PR head before and after retrieving changes and again before publishing. For Gemini findings on valid added lines, it verifies the originating filename, maps the patch line to the source file line, and checks the head before each inline comment. Open **Files changed** to see those comments. Each report identifies its commit because the head check and publish request are separate GitHub API calls.

## Running the Application

In PowerShell, activate the backend virtual environment and run this from the `backend` directory:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

`main:app` tells Uvicorn to load `app` from `backend/main.py`. Once the terminal reports `Application startup complete`, open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) or [the health endpoint](http://127.0.0.1:8000/health).

| Endpoint | Response |
| --- | --- |
| `GET /` | `{"message": "ReviewPilot API"}` |
| `GET /health` | `{"status": "ok"}` |
| `POST /reviews/validate` | Returns the validated request with HTTP `200`, or field-level validation errors with HTTP `422`. |
| `POST /webhooks/github` | Verifies the signature for supported PR actions. With a GitHub token, authorized repositories receive a scheduled commit-specific AI review, and other repositories receive a count-only comment. Acknowledges pings and ignores unrelated events. |

Press `Ctrl+C` in the server terminal to stop Uvicorn.

### API Documentation

While the server is running on port `8000`, open [Swagger UI](http://127.0.0.1:8000/docs) to browse and try the routes. Expand **GET /health**, select **Try it out**, then **Execute**. Expect HTTP `200` with `{"status":"ok"}`. The [OpenAPI schema](http://127.0.0.1:8000/openapi.json) contains the API description in JSON.

To try request validation, execute **POST /reviews/validate** with `{"repository":"example/ReviewPilot-Demo-App","pull_request_number":42}`. Change `42` to `0` to see the validation error for `pull_request_number`.

To run the backend for webhook testing, use the following command from the `backend` directory with the virtual environment active.

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --env-file ../.env
```

The `--env-file ../.env` option loads the root configuration file. Follow the [Step 2.11 manual verification](docs/LEARNING.md#step-211--implement-webhook-signature-verification) to send a signed local request.

### GitHub Webhook Setup

With the backend running, use VS Code's Ports view to forward port 8000, set the visibility to Public, and copy the forwarded HTTPS address. In the demo repository's **Settings → Webhooks**, configure the address followed by `/webhooks/github`, JSON content, the same webhook secret as the backend, and the pull request event subscription.

For publishing comments, configure a fine-grained personal access token restricted to the demo repository with **Pull requests → Read and write** permission. Semgrep also needs **Contents → Read** when fetching files from a private repository. Add the token as `GITHUB_TOKEN` in the root `.env` and restart Uvicorn so it loads the updated configuration. [GitHub comment permissions](https://docs.github.com/en/rest/issues/comments#create-an-issue-comment) · [GitHub blob permissions](https://docs.github.com/en/rest/git/blobs#get-a-blob)

Push a change to a branch with an open PR or redeliver an existing PR event and check **Recent Deliveries**. For supported actions, the endpoint returns a successful acknowledgment containing the PR number and the status of comment publishing. A count-only comment returns `changed_file_count`, `comment_status: "published"` and a `comment_id`. An authorized AI review returns `comment_status: "scheduled"` and `head_sha`; file retrieval and summary publication take place in the background. A signed event without a head SHA returns `comment_status: "skipped_missing_head"` for an authorized review with a token. Check the PR conversation for the resulting comment. Keep VS Code and the backend running during the test.

## Running Automated Tests

### Backend CI on GitHub

The **Backend CI** workflow runs on pushes to `main` or `master` and on pull requests targeting either branch. A GitHub-hosted Ubuntu runner sets up Python 3.13, installs `backend/requirements-dev.txt`, and runs `python -m pytest -q` from `backend`. The tests mock external services and scanners. Once the workflow file has been pushed, open **Actions → Backend CI** in the ReviewPilot repository to see direct-push runs. For a PR, the job also appears under **Checks**. [GitHub workflow triggers](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#on)

### Backend Test Setup

In PowerShell, activate `backend/.venv` and run these commands from the repository root:

```powershell
python -m pip install -r .\backend\requirements-dev.txt
python -m pytest --version
```

The development requirements include the backend runtime packages, Pytest and `httpx2`. The version check should report `pytest 9.2.0`.

### Run the Backend Tests

In PowerShell with `backend/.venv` active, switch to the `backend` directory and run:

```powershell
python -m pytest -q
```

`-q` shows a short result summary. The Day 3 suite reported `103 passed`. The tests use FastAPI's `TestClient` to exercise the app in the test process without starting Uvicorn, HTTPX's `MockTransport` to simulate GitHub API responses, and `unittest.mock.AsyncMock` to simulate Gemini SDK responses. The integration tests exercise the actual authorization, sanitization, structured response validation, commit checks, line mapping and summary and inline comment publication logic without sending requests to external services.

## Security Considerations

- GitHub webhook signature verification.
- Minimum required repository permissions.
- Environment-based credential management.
- Confidential information redaction.
- Authorized external AI analysis.
- Isolated execution of untrusted PR code.
- Separation of AI suggestions from verified test failures.

## Limitations

- AI-generated review findings may contain false positives.
- Static analysis cannot detect every security vulnerability.
- Automated UI and API testing requires configured test suites and a runnable application environment.
- Passing automated checks does not guarantee that software is completely bug-free or secure.

## Development Roadmap

See PLAN.md for the seven-day incremental development roadmap.

## Future Enhancements

- GitHub App installation.
- Multi-repository support.
- Intelligent regression test selection.
- AI-generated test scenarios.
- Autonomous code review agents.
- Background job processing.
- Advanced review analytics.
- Jira and Slack integration.

## Author

Akash Kush
