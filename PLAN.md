# ReviewPilot — Development Plan

## Project Goal

Build an AI-powered Pull Request Review, Security Analysis and Automated Quality Assurance Platform that integrates with GitHub.

## Current Progress

- Current day: Day 6
- Current step: 6.5 — Checkout the correct PR code
- Project status: In progress
- Last verified milestone: 6.4 — Configure the demo repository's PR workflow

Follow AGENTS.md throughout development.

Complete one step at a time. Mark a step complete only after successful verification and user confirmation.

The seven-day timeline is a target, not a strict deadline.

---

# Day 1 — Python Setup and FastAPI Fundamentals

## Objective

Create a working Python backend from scratch and understand the development environment.

### Tasks

- [x] 1.1 Verify Python, pip, Git and VS Code setup.
- [x] 1.2 Initialize ReviewPilot Git repository.
- [x] 1.3 Create backend directory and .gitignore.
- [x] 1.4 Create and activate Python virtual environment.
- [x] 1.5 Understand and install FastAPI and Uvicorn.
- [x] 1.6 Understand requirements.txt and dependency management.
- [x] 1.7 Create the first FastAPI application.
- [x] 1.8 Implement root and health-check endpoints.
- [x] 1.9 Run the application using Uvicorn.
- [x] 1.10 Explore Swagger documentation.
- [x] 1.11 Learn Pydantic models, type hints and request validation.
- [x] 1.12 Understand synchronous and asynchronous functions.
- [x] 1.13 Install and understand Pytest and TestClient dependencies.
- [x] 1.14 Write and execute the first backend tests.
- [x] 1.15 Update documentation and complete knowledge review.

## Completion Criteria

- FastAPI backend runs locally.
- Health-check endpoint returns a successful response.
- Automated tests pass.
- Virtual environments and dependency management are understood.

---

# Day 2 — GitHub Integration and Webhooks

## Objective

Detect real Pull Request events and automatically interact with GitHub.

### Tasks

- [x] 2.1 Understand GitHub REST API and Webhooks.
- [x] 2.2 Understand PR numbers, Git diffs, branches and commit SHAs.
- [x] 2.3 Create a separate ReviewPilot-Demo-App repository.
- [x] 2.4 Create sample code files and a test Pull Request.
- [x] 2.5 Understand GitHub authentication and permissions.
- [x] 2.6 Configure environment variables and .env.example.
- [x] 2.7 Install and understand HTTPX.
- [x] 2.8 Create a GitHub API client.
- [x] 2.9 Fetch PR details and changed files.
- [x] 2.10 Implement the GitHub webhook endpoint.
- [x] 2.11 Implement webhook signature verification.
- [x] 2.12 Configure a local development tunnel.
- [x] 2.13 Configure the GitHub repository webhook.
- [x] 2.14 Handle opened, synchronize and reopened events.
- [x] 2.15 Automatically publish a PR comment.
- [x] 2.16 Test webhook and GitHub API integration.
- [ ] 2.17 Update documentation and complete knowledge review. Documentation updated; knowledge review deferred at the user's request.

## Completion Criteria

Creating or updating a PR in the demo repository triggers ReviewPilot, retrieves the appropriate code changes and posts an automatic comment on the correct PR.

---

# Day 3 — AI-Powered Code Review

## Objective

Analyse PR code changes and generate meaningful review suggestions.

### Tasks

- [x] 3.1 Understand LLM APIs and structured responses.
- [x] 3.2 Select an AI provider.
- [x] 3.3 Configure the AI API key securely.
- [x] 3.4 Install the required AI dependencies.
- [x] 3.5 Create an AI review service.
- [x] 3.6 Analyse a small sample code snippet.
- [x] 3.7 Define structured review finding models.
- [x] 3.8 Design the code review prompt.
- [x] 3.9 Analyse authorized, sanitized PR changes.
- [x] 3.10 Classify findings by category and severity.
- [x] 3.11 Generate code improvement suggestions.
- [x] 3.12 Publish a PR review summary.
- [x] 3.13 Publish inline comments on valid changed lines.
- [x] 3.14 Associate findings with the reviewed commit SHA.
- [x] 3.15 Test AI integration using mocked responses.
- [x] 3.16 Update documentation and complete knowledge review. Independent exercise deferred at the user's request.

## Completion Criteria

A PR automatically receives AI-generated review findings, explanations and suggested fixes.

AI findings are clearly distinguished from verified bugs.

---

# Day 4 — Security and Static Code Analysis

## Objective

Detect security vulnerabilities and confidential information exposure using independent scanning tools.

### Tasks

- [x] 4.1 Understand SAST, secret scanning and dependency scanning.
- [x] 4.2 Install and understand Semgrep.
- [x] 4.3 Run Semgrep against controlled sample code.
- [x] 4.4 Integrate Semgrep scan results.
- [x] 4.5 Install and understand Gitleaks.
- [x] 4.6 Scan for dummy hardcoded credentials.
- [x] 4.7 Redact detected sensitive information.
- [x] 4.8 Ensure secret scanning precedes external AI analysis.
- [x] 4.9 Implement a common finding model.
- [x] 4.10 Combine security and AI review results.
- [x] 4.11 Implement basic finding deduplication.
- [x] 4.12 Publish consolidated PR reports.
- [x] 4.13 Test security scanning functionality.
- [x] 4.14 Update documentation and complete knowledge review. The user approved closing Day 4 and deferred the knowledge review and independent exercise.

### Optional Tasks

- [x] Integrate OSV-Scanner for dependency vulnerabilities.
- [x] Integrate Ruff for Python code quality.

## Completion Criteria

ReviewPilot detects supported security issues and exposed dummy credentials and reports findings without exposing secret values.

---

# Day 5 — Playwright and API Automation

The user approved moving to Day 6 with the demo app and API smoke tests verified. The unfinished Day 5 steps stay open. The Playwright runtime and browser artifacts still need verification before the Day 6 browser workflow can be verified.

## Objective

Write and execute real automated functional and regression tests.

### Tasks

- [ ] 5.1 Understand unit, integration, API, UI and regression testing.
- [x] 5.2 Extend ReviewPilot-Demo-App into a small task management application.
- [x] 5.3 Implement minimal login, task creation, filtering and API functionality.
- [ ] 5.4 Create the demo application's testing environment.
- [ ] 5.5 Install Python Playwright and Pytest dependencies.
- [ ] 5.6 Install Playwright browser binaries.
- [ ] 5.7 Understand browser, context and page objects.
- [ ] 5.8 Write the first browser automation test. Smoke test written, Playwright execution pending.
- [ ] 5.9 Learn locators, assertions and automatic waiting.
- [ ] 5.10 Implement positive and negative UI tests.
- [ ] 5.11 Introduce Pytest fixtures.
- [ ] 5.12 Introduce Page Object Model.
- [ ] 5.13 Introduce conftest.py and pytest.ini.
- [ ] 5.14 Implement parameterized tests.
- [x] 5.15 Implement API automation tests using HTTPX or Requests.
- [ ] 5.16 Capture screenshots and traces for failed UI tests.
- [ ] 5.17 Generate machine-readable test reports. API JUnit XML verified, UI JUnit XML pending.
- [ ] 5.18 Update documentation and complete knowledge review.

## Completion Criteria

The demo application has working Playwright and API regression suites that can be executed locally.

---

# Day 6 — GitHub Actions and Quality Gates

## Objective

Integrate automated testing into the Pull Request review lifecycle.

### Tasks

- [x] 6.1 Understand CI/CD and GitHub Actions.
- [x] 6.2 Understand workflows, jobs, steps and runners.
- [x] 6.3 Create the first GitHub Actions workflow.
- [x] 6.4 Configure the demo repository's PR workflow.
- [ ] 6.5 Checkout the correct PR code. Checkout and SHA verification validated locally. Hosted run awaits the user's push.
- [ ] 6.6 Install dependencies in the CI environment.
- [ ] 6.7 Start the demo application.
- [ ] 6.8 Execute API automation tests.
- [ ] 6.9 Execute Playwright regression tests.
- [ ] 6.10 Upload test reports and failure artifacts.
- [ ] 6.11 Retrieve authenticated workflow results in ReviewPilot.
- [ ] 6.12 Associate results with repository, PR number and commit SHA.
- [ ] 6.13 Handle pending, failed and outdated workflow results.
- [ ] 6.14 Implement basic quality gate rules.
- [ ] 6.15 Publish a quality check status on GitHub.
- [ ] 6.16 Configure required checks where supported.
- [ ] 6.17 Verify the complete PR review and testing workflow.
- [ ] 6.18 Update documentation and complete knowledge review.

## Completion Criteria

Creating a PR automatically triggers code review, security analysis and configured automated tests. ReviewPilot combines the results into a quality report.

---

# Day 7 — Persistence, Dashboard and Final Demonstration

## Objective

Create a demonstrable MVP with review history and documentation.

### Tasks

- [ ] 7.1 Understand SQLAlchemy and PostgreSQL integration.
- [ ] 7.2 Configure PostgreSQL.
- [ ] 7.3 Create database models for review runs and findings.
- [ ] 7.4 Understand database migrations.
- [ ] 7.5 Store review and test results.
- [ ] 7.6 Implement review history APIs.
- [ ] 7.7 Verify Node.js and npm installation.
- [ ] 7.8 Initialize the React frontend.
- [ ] 7.9 Connect React with FastAPI.
- [ ] 7.10 Display PR review history.
- [ ] 7.11 Display findings and severity counts.
- [ ] 7.12 Display automated test results.
- [ ] 7.13 Implement basic duplicate review prevention.
- [ ] 7.14 Verify outdated review handling.
- [ ] 7.15 Write complete setup and architecture documentation.
- [ ] 7.16 Create demonstration PRs containing controlled bugs.
- [ ] 7.17 Verify the complete end-to-end system.
- [ ] 7.18 Document known limitations.
- [ ] 7.19 Complete final project knowledge review.

## Completion Criteria

A working portfolio MVP demonstrates automatic PR detection, AI review, security scanning, test execution integration and quality reporting.

If time is limited, postpone the dashboard and prioritize the complete GitHub review workflow.

---

# Demo Application

Repository: ReviewPilot-Demo-App

A small task management application used to verify ReviewPilot against real Pull Requests.

Planned demonstration scenarios:

- [ ] Hardcoded dummy credentials.
- [ ] Potential security vulnerability.
- [ ] Incorrect business logic.
- [ ] Broken UI functionality.
- [ ] Incorrect API response.
- [ ] Missing input validation.
- [ ] Code quality improvement opportunity.
- [ ] Clean PR with passing checks.

Use only controlled test data and dummy credentials.

---

# Future Enhancements

Do not implement these until the core MVP is working.

- [ ] GitHub App installation and multi-repository onboarding.
- [ ] Redis and Celery background processing.
- [ ] Advanced asynchronous review processing.
- [ ] Intelligent regression test selection.
- [ ] AI-generated test scenarios.
- [ ] AI-generated Playwright tests.
- [ ] Autonomous code review agent.
- [ ] Advanced dependency analysis.
- [ ] User authentication and authorization.
- [ ] Production deployment.
- [ ] Advanced Docker Compose setup.
- [ ] Jira and Slack integrations.
- [ ] Review accuracy and performance benchmarks.

---

# Development Decisions

Record important architectural decisions here as they are made.

# Blockers

Record unresolved development issues here.

# Progress Log

- 2026-12-13 — Step 1.1 verified in VS Code PowerShell. Python 3.13.3, pip 25.0.1 for Python 3.13, Git 2.43.0 for Windows, VS Code 1.150.0 (x64) and the Microsoft Python extension were confirmed.
- 2026-12-13 — Step 1.2 verified. Git reported ReviewPilot as the repository root, with the initial branch named `master`, no commits, and the project documents untracked.
- 2026-12-13 — Step 1.3 verified. `backend/` exists, and the root `.gitignore` ignores local Python environments, Python and Pytest caches, and local environment files while allowing `.env.example` to be tracked.
- 2026-12-13 — Step 1.4 verified. PowerShell resolved Python 3.13.3 and pip 25.0.1 from `backend/.venv`, and the user confirmed the same interpreter was selected in VS Code.
- 2026-12-13 — Step 1.5 verified. FastAPI 0.168.0 and Uvicorn 0.56.0 are installed in `backend/.venv`, and `python -m pip check` reported no broken requirements.
- 2026-12-13 — Step 1.6 verified. `backend/requirements.txt` pins both direct backend dependencies. An offline pip dry run accepted both pins in `backend/.venv`, and `pip check` passed.
- 2026-12-13 — Step 1.7 verified. Importing `app` from `backend/main.py` using the backend virtual environment produced a `FastAPI` instance.
- 2026-12-14 — Step 1.8 verified. FastAPI registered `GET /` and `GET /health`, and both handlers returned the expected dictionaries. HTTP verification through Uvicorn is scheduled for Step 1.9.
- 2026-12-15 — Step 1.9 completed. Uvicorn started successfully on a temporary loopback port. `GET /` and `GET /health` returned HTTP 200 with the expected JSON, and `GET /missing` returned HTTP 404.
- 2026-12-15 — Step 1.10 verified. `/docs` served Swagger UI, `/openapi.json` listed both GET routes, and the user executed `GET /health` from Swagger UI.
- 2026-12-15 — Step 1.11 verified. `POST /reviews/validate` returned HTTP 200 for valid input and HTTP 422 with field-level errors for invalid input. The user tried both cases. The two GET routes still returned HTTP 200.
- 2026-12-16 — Step 1.12 complete. The standalone exercise took 2.00 seconds for two sequential waits and 1.01 seconds for concurrent waits. The user confirmed running the exercise.
- 2026-12-16 — Step 1.13 verified. Pytest 9.2.0 and httpx2 2.18.1 are pinned in `backend/requirements-dev.txt`. TestClient returned HTTP 200 and `{"status":"ok"}` for `GET /health`, and the offline pip dry run and `pip check` passed.
- 2026-12-16 — Step 1.14 verified. All four backend tests passed. They cover the root and health responses, acceptance of a valid review request, and the field error for a zero pull request number. The user also reran the suite.
- 2026-12-16 — Day 1 complete. The user finished the knowledge review and added a missing-repository validation test. The backend suite passed all five tests.
- 2026-12-16 — Step 2.1 complete. Reviewed GitHub's inbound webhook and ReviewPilot's separate outbound REST API request for pull request data.
- 2026-12-16 — Step 2.2 complete. The user identified that tests must run again when a pull request points to a new head commit.
- 2026-12-17 — Step 2.3 verified. The user's GitHub screenshot shows the public `ReviewPilot-Demo-App` repository with `README.md` on `main` at initial commit `343db42`.
- 2026-12-17 — Step 2.4 verified. Demo PR #1 is open from `feature/sample-code` into `main` and adds `dice_roller.py`.
- 2026-12-17 — Step 2.5 complete. Reviewed public PR reads and repository-level permissions for reading private PR data and posting comments.
- 2026-12-17 — Step 2.6 verified. Python received dummy GitHub settings from PowerShell, and Git ignored `.env` while recognizing `.env.example` as eligible for tracking.
- 2026-12-17 — Step 2.7 verified. HTTPX 0.29.0 imports in `backend/.venv`, its runtime pin is satisfied, and `pip check` passed.
- 2026-12-18 — Step 2.8 verified locally and confirmed by the user. Three configuration cases passed for the GitHub client, and all five existing backend tests passed.
- 2026-12-20 — Step 2.9 confirmed by the user. All nine backend tests passed, and a live GitHub request retrieved public demo PR #1 and its changed file, `dice_roller.py`.
- 2026-12-20 — Step 2.10 verified with fourteen passing backend tests and the generated webhook OpenAPI schema. The user confirmed proceeding to the next step.
- 2026-12-20 — Step 2.11 verified with twenty passing backend tests, GitHub's HMAC test vector, and Uvicorn's placeholder environment loading check. The user confirmed starting the backend.
- 2026-12-20 — Step 2.12 verified. The user forwarded port 8000 through VS Code and confirmed a successful GitHub delivery to the tunnel.
- 2026-12-20 — Step 2.13 verified. The user pushed a commit to the existing demo PR and confirmed the signed pull request delivery returned the expected acknowledgment for the `synchronize` action and PR #1.
- 2026-12-20 — Step 2.14 verified. After correcting the example GitHub token handling, all thirty tests passed, the running backend returned one changed file for demo PR #1, and the user confirmed successful GitHub redelivery.
- 2026-12-21 — Step 2.15 verified. All thirty-two backend tests passed, and the user supplied a screenshot of the automatically published ReviewPilot comment on the demo PR with one changed file.
- 2026-12-21 — Step 2.16 verified. The user confirmed the complete live integration flow worked, and the backend suite was rerun with thirty-two passing tests.
- 2026-12-21 — Steps 3.1 and 3.2 completed. Reviewed structured LLM responses and selected the Gemini API with the user's confirmation. Google's documentation confirms Python SDK and Pydantic-compatible structured output support.
- 2026-12-21 — Step 3.3 verified. The user stored the Gemini API key in the root environment file, python-dotenv loaded it successfully without displaying it, and Git confirmed the file is ignored.
- 2026-12-21 — Step 3.4 verified. Google GenAI 3.12.0 imported successfully, the runtime pin was satisfied, pip check passed, and all 32 backend tests passed.
- 2026-12-22 — Step 3.5 confirmed. The standalone async Gemini review service was verified using mocked SDK responses, and all 38 backend tests passed.
- 2026-12-22 — Step 3.6 confirmed. The earlier live Gemini review identified division by zero in a synthetic snippet. All 38 backend tests passed again, and a repeat live request returned HTTP 503 due to temporary model demand.
- 2026-12-22 — Step 3.7 confirmed. Defined Pydantic review finding and result models with category and severity enums. All 51 backend tests passed, including 13 new model validation cases.
- 2026-12-22 — Step 3.8 confirmed. Expanded the prompt, requested structured JSON using the Pydantic schema, and validated responses locally. All 56 backend tests passed. Live verification of the structured request is pending.
- 2026-12-23 — Step 3.9 confirmed. All 69 backend tests passed, and the public demo PR patch was retrieved, sanitized and inspected. The configured Helium model timed out on two attempts. A temporary Gemini 3.5 Flash-Lite override returned a valid empty findings list, confirming live structured PR analysis.
- 2026-12-23 — Step 3.10 verified with 70 passing tests. Defined the classification criteria for category and severity. The user authorized continuing through Step 3.12 before live PR testing.
- 2026-12-23 — Step 3.11 verified with 71 passing tests. Improved the suggestion instructions and rejected whitespace-only suggestions.
- 2026-12-23 — Step 3.12 implemented with 76 passing tests. Signed webhook processing schedules authorized AI review and publication of a GitHub summary. Live PR publication awaits the user's demo branch push and confirmation.
- 2026-12-23 — Step 3.12 confirmed. After an initial GitHub webhook delivery timeout, the user confirmed successful automatic publication of a ReviewPilot AI Review comment on demo PR #1. Gemini reported one medium-severity bug in `dice_roller.py`, identifying subtraction of the modifier instead of addition and recommending the corrected expression.
- 2026-12-23 — Step 3.13 implemented with 89 passing tests. Maps valid added patch lines to actual file lines and publishes inline comments using the event commit after a current-head check. Read-only live demo mapping confirmed patch line 43 maps to file line 42. Live inline publication awaits user testing and confirmation.
- 2026-12-23 — Step 3.13 confirmed. The user verified that inline review comments work in the demo PR.
- 2026-12-23 — Step 3.14 implemented with 96 passing tests. The review associates findings with the signed event commit, checks the head around background patch retrieval and publication, and includes the commit SHA in the summary. Read-only demo verification accepted the current head before and after retrieval and rejected a stale SHA. User confirmation awaits.
- 2026-12-23 — Step 3.14 confirmed based on passing automated tests and live read-only GitHub commit checks. The user authorized completing the remaining Day 3 steps.
- 2026-12-23 — Step 3.15 verified. Seven additional integration cases exercise the signed webhook through the real application logic with GitHub MockTransport and mocked Gemini SDK responses, covering successful structured findings, empty results, malformed responses, timeouts and stale events. The complete suite reported 103 passing tests.
- 2026-12-23 — Step 3.16 documentation updated. The Day 3 knowledge review and independent coding exercise await user participation or confirmation.
- Step 3.16 closed after the five-topic knowledge review. The user confirmed moving on to Day 4 and deferred the independent Python exercise.
- Step 4.1 verified with a knowledge check on SAST, secret scanning, dependency scanning, and checking patches for credentials before sending them to Gemini.
- Step 4.2 verified. The standalone Windows CLI reported Semgrep 1.190.0 from the repository-root virtual environment.
- Step 4.3 verified. Semgrep returned one finding on the line that would log an API key in a synthetic Python sample. The status-only log call had no finding, and the scan reported no errors.
- Step 4.4 verified. The backend parsed the real Semgrep report into one typed finding on line 4. Eight parser cases and all 111 backend tests passed.
- Step 4.5 verified. The user installed Gitleaks with Winget, and the installed Windows executable reported version 8.30.1.
- Step 4.6 verified. Gitleaks found one synthetic API key on line 2, masked it in the JSON and terminal output, and reported zero findings for the clean sample.
- Step 4.7 verified. A masked Gitleaks report was used to redact a synthetic patch while preserving its line mapping. Ten redaction cases and all 121 backend tests passed.
- Step 4.8 verified. Real Gitleaks scans redacted a synthetic snippet and patch before a mocked Gemini request, and missing Gitleaks prevented client creation. All 134 backend tests passed.
- Step 4.9 verified. Sample findings from Gemini, Semgrep and Gitleaks validated against the common model. Gemini's response schema matched the committed schema, and all 145 backend tests passed.
- Step 4.10 verified. A local example combined Gemini, Semgrep and Gitleaks findings while preserving their origins and line types. Ten combiner cases and all 155 backend tests passed.
- Step 4.11 verified. The combiner now removes exact repeated findings in first-seen order. Nine new deduplication cases and all 164 backend tests passed.
- Step 4.12 verified. Real Gitleaks and Semgrep results appeared in one deduplicated report with mocked Gemini and GitHub. Failure and stale-head cases passed, and the full backend suite reported 169 passing tests.
- Step 4.13 verified. Four new regression cases cover partial secret scanning, unsafe redaction locations and Semgrep filename mapping. All 173 backend tests passed. A signed local webhook also produced a three-tool report with real scanners and mocked GitHub and Gemini. The user plans to verify the live demo PR after Day 4.
- The user confirmed that the live ReviewPilot workflow worked after pushing a commit to the demo PR. The Day 4 walkthrough is documented, and the knowledge review remains open.
- Optional OSV-Scanner task verified. The local dependency check scanned both backend requirements files with OSV-Scanner 2.8.1 and returned exit code 0. A separate check confirmed that the script propagates finding and failure exit codes.
- Optional Ruff task verified. Ruff 0.17.8 passed the backend check and flagged a synthetic unused import. All 173 backend tests passed, and OSV found no known issues among the nine declared packages after adding Ruff.
- Step 4.14 closed at the user's request after documentation and live demo verification. The knowledge review and exercise were deferred. The next step is 5.1.
- The demo task app was verified in Chrome, and all five live HTTPX API tests passed with a JUnit report. A Playwright smoke test exists. The user approved moving to Day 6 before Playwright runtime verification and the remaining Day 5 walkthroughs.
- Step 6.1 verified. The user explained that GitHub Actions runs the demo tests and ReviewPilot adds their results to the PR report.
- Step 6.2 verified. The user identified the Pytest command as a step in the backend test job. The walkthrough covered the workflow trigger and the runner that executes the steps.
- Step 6.3 implemented locally. ReviewPilot's Backend CI runs on pushes to `main` or `master` and on PRs targeting either branch. YAML validation and all 173 backend tests passed. Hosted verification is pending.
- Step 6.3 verified on GitHub. The user's screenshot shows Backend CI run #1 succeeded after pushing commit `e8fa914` to `master`.
- Step 6.4 implemented locally in the demo repository. The workflow targets PRs into `main`, and the job script printed the expected PR number and head SHA in a local check. Hosted verification is pending.
- Step 6.4 verified on GitHub. The user's screenshot shows Demo PR CI run #1 succeeded and logged demo PR #1 with head commit `f5249db`.
- Step 6.5 implemented locally. Demo PR CI checks out the event's head SHA, then verifies it with `git rev-parse HEAD`. Local validation passed for matching and mismatched SHAs. Hosted verification is pending.
