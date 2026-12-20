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
| AI integration | Gemini API or OpenAI API |
| Security analysis | Semgrep |
| Secret scanning | Gitleaks |
| Dependency scanning | OSV-Scanner |
| Code quality | Ruff |
| Repository integration | GitHub REST API and Webhooks |
| CI/CD | GitHub Actions |
| Containerization | Docker |

The technology stack may evolve during implementation.

## Planned Architecture

The working Day 2 integration receives signed GitHub pull request events through a VS Code tunnel, fetches the changed files for supported actions, and publishes a short summary comment using the configured GitHub token. The backend tests cover this workflow with mocked GitHub responses.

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

The demo application will contain a minimal task management system with a user interface, backend APIs and regression test suites.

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

The `-r` flag tells pip to read the pinned versions from `backend/requirements.txt`, including HTTPX for outbound GitHub API requests. The package locations should be inside `backend\.venv\Lib\site-packages`, and the final command should report `No broken requirements found.`

### Other Components

Frontend installation instructions: Pending implementation.

Database configuration: Pending implementation.

### GitHub Environment Variables

The root `.env.example` documents settings for the GitHub integration. The outbound client in `backend/github_client.py` reads `GITHUB_TOKEN` from the process environment when it is created. With the variable unset, blank, or set to the example placeholder, the client omits the authorization header for public reads. `GITHUB_WEBHOOK_SECRET` is used to verify the signature of each incoming webhook.

Use `.env.example` as a reference for creating a local `.env` in the project root. Keep real credentials out of tracked files. Uvicorn can load the root file through its `--env-file` option using the installed `python-dotenv` dependency.

The GitHub client module also provides async functions to fetch PR details and changed files by repository and PR number. See the [Step 2.9 verification instructions](docs/LEARNING.md#step-29--fetch-pr-details-and-changed-files).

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
| `POST /webhooks/github` | Verifies the signature, fetches changed files for supported PR actions, and publishes a summary comment when a GitHub token is configured. Acknowledges pings and ignores unrelated events. |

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

For publishing comments, configure a fine-grained personal access token restricted to the demo repository with **Pull requests → Read and write** permission. Add it as `GITHUB_TOKEN` in the root `.env` and restart Uvicorn so it loads the updated configuration.

Push a change to a branch with an open PR or redeliver an existing PR event and check **Recent Deliveries**. For supported actions, the endpoint returns a successful acknowledgment containing the PR number, `changed_file_count`, and the status of comment publishing. With a valid token, the response includes `comment_status: "published"` and a `comment_id`. Check the PR conversation for the summary comment. Keep VS Code and the backend running during the test.

## Running Automated Tests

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

`-q` shows a short result summary. The Day 2 suite reported `32 passed`. The tests use FastAPI's `TestClient` to exercise the app in the test process without starting Uvicorn, and HTTPX's `MockTransport` to simulate GitHub API responses.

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
