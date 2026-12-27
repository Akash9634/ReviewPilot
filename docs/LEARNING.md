# ReviewPilot — Learning Notes

## Purpose

This document records the technical concepts, commands, dependencies, architectural decisions and troubleshooting experience gained while developing ReviewPilot.

Update this document after every verified development milestone.

Keep explanations practical and beginner-friendly.

---

# Day 1 — Python and FastAPI

Status: Complete.

## Step 1.1 — Development Environment Verification

### What We Verified

VS Code PowerShell can find the Python interpreter, pip, Git and the VS Code command-line launcher. The Microsoft Python extension is installed and will help select the project interpreter when we create a virtual environment.

### Commands Executed

Run these commands in VS Code PowerShell from `C:\Users\akash\Desktop\ReviewPilot`.

| Command | Purpose | Observed result |
| --- | --- | --- |
| `python --version` | Check which Python the shell runs | Python 3.13.3 |
| `python -m pip --version` | Check pip through that Python interpreter | pip 25.0.1 for Python 3.13 |
| `git --version` | Check the Git installation | `git version 2.43.0.windows.1` |
| `code --version` | Check the VS Code command-line launcher | VS Code 1.150.0 (x64) |

The user also confirmed the **Python** extension by **Microsoft** (`ms-python.python`) was installed in VS Code.

### Concepts and Troubleshooting

Python runs our backend code, while pip installs Python packages. The `-m` flag tells Python to run a module. Using `python -m pip` ties pip to the interpreter selected by `python`, which helps when several Python versions are installed. A separate interpreter selection for the project will come with the virtual environment setup.

If PowerShell cannot find `python`, try `py --version` and `py -m pip --version` from the same directory. `py` is the Windows Python launcher when available. If PowerShell cannot find `code`, check the VS Code version in **Help → About**.

### Dependencies and Files

This step verified existing tools and required no installations. `PLAN.md` records the completed check, and this entry records the verification results.

## Step 1.2 — Initialize the Local Git Repository

The user initialized Git in `C:\Users\akash\Desktop\ReviewPilot`. Git keeps repository metadata in `.git`, where it records branch and commit information. The working tree is the project directory where we edit files. Git initially reports the project documents as untracked, and a commit records a snapshot of the files staged for that commit.

### Verification

The checks ran from `C:\Users\akash\Desktop\ReviewPilot`.

| Command | Purpose | Observed result |
| --- | --- | --- |
| `git rev-parse --show-toplevel --is-inside-work-tree` | Print the repository root and whether the shell is inside its working tree | `C:/Users/akash/Desktop/ReviewPilot` and `true` |
| `git status --short --branch` | Show the branch and file states in a compact format | `No commits yet on master`. Git used `??` to identify untracked project files. |

The verification shell ran under a different Windows account from the repository owner, so Git initially reported dubious ownership. The commands succeeded with `-c safe.directory=C:/Users/akash/Desktop/ReviewPilot`, which applied to each invocation, and `--no-optional-locks`, which disabled optional operations that take locks. No Git configuration was changed.

### Dependencies and Files

This step used the existing Git installation. The local repository metadata is in `.git`. `PLAN.md` and this learning entry record the verification. The next step adds `.gitignore` rules for files Git should ignore before we start staging project files.

## Step 1.3 — Create the Backend Directory and Git Ignore Rules

The user created `backend/` and the root `.gitignore`. The backend directory will hold the FastAPI application and its tests. Git tracks files, so an empty directory becomes part of the repository once it contains a tracked file. This step used the existing Git installation and required no new dependencies.

The `.gitignore` file was initially empty. We added `.venv/` for the local Python environment, `__pycache__/` for generated Python bytecode, and `.pytest_cache/` for Pytest's cache. A trailing `/` limits a pattern to directories. We also added `.env` and `.env.*` for local settings that may contain credentials, followed by `!.env.example` to keep the placeholder template eligible for tracking. `!` makes an exception to an earlier matching rule. These rules apply to untracked files. A file already tracked by Git remains tracked even if a rule later matches it.

### Verification

Run these commands in PowerShell from `C:\Users\akash\Desktop\ReviewPilot`.

```powershell
Get-Item -LiteralPath 'backend' | Select-Object Name,PSIsContainer
git check-ignore -v -- backend/.venv/pyvenv.cfg backend/__pycache__/main.cpython-313.pyc backend/.pytest_cache/v/cache/nodeids .env backend/.env backend/.env.local
git check-ignore -- .env.example backend/.env.example backend/main.py
```

PowerShell reported `PSIsContainer` as `True` for `backend`. The first Git command printed the matching rule for each of the six ignored paths. The second printed nothing and returned exit code `1`, confirming that neither template path nor `backend/main.py` was ignored. `--` marks the start of the paths. We used `-v` for the first check because it prints the rules and left it off the second because it can print exception rules too. Git checked the patterns without creating any of the example files.

## Step 1.4 — Create and Activate a Python Virtual Environment

A virtual environment gives the backend its own package directory. Python's built-in `venv` module creates the interpreter launcher, configuration file (`pyvenv.cfg`), activation scripts, and a copy of pip inside `backend/.venv`. We used the verified Python 3.13.3 installation and added no third-party application packages. In a Java project, Maven or Gradle selects project dependencies for the classpath. Here, the virtual environment controls where Python looks for installed packages, and we will record the backend's dependencies in a later step.

### Commands and Verification

Run these commands in PowerShell from `C:\Users\akash\Desktop\ReviewPilot`.

| Command | Purpose | Observed result |
| --- | --- | --- |
| `python -m venv .\backend\.venv` | Run the built-in `venv` module to create the environment | The environment was created in `backend/.venv`. |
| `.\backend\.venv\Scripts\Activate.ps1` | Put the environment's `Scripts` directory first on the current shell's `PATH` | The `(.venv)` prompt appeared. |
| `(Get-Command python).Source` | Show which executable PowerShell resolves | `backend\.venv\Scripts\python.exe` under the repository root |
| `python --version` | Confirm the version of the active interpreter | Python 3.13.3 |
| `python -m pip --version` | Confirm which interpreter and package directory pip uses | pip 25.0.1 from `backend\.venv\Lib\site-packages` |

The user selected the same interpreter with **Python: Select Interpreter** in VS Code. Activation applies to the current terminal. If a fresh terminal resolves Python outside the environment, rerun `Activate.ps1` from the repository root and check the path again. If PowerShell blocks script execution, record the error before changing any settings.

Git confirmed that `.venv/` in the root `.gitignore` covers `backend/.venv/pyvenv.cfg`. The environment stays local, while the setup instructions are recorded in `README.md` and the milestone is recorded in `PLAN.md`.

## Step 1.5 — Install FastAPI and Uvicorn

FastAPI defines API routes and validates input, similar to the role of Spring MVC in a Spring Boot REST application. It uses Starlette for web features and Pydantic for data validation. Uvicorn listens for HTTP requests and passes them to FastAPI through ASGI, the interface between the server and the application. Uvicorn plays a similar role to embedded Tomcat in a typical Spring Boot web app.

FastAPI and Uvicorn are direct dependencies because we requested both by name. pip also installs the packages they require, such as Starlette and Pydantic. Those are transitive dependencies, similar to the libraries Maven downloads for a dependency declared in `pom.xml`.

### Commands and Verification

Run these commands from `C:\Users\akash\Desktop\ReviewPilot` in PowerShell with `backend/.venv` active.

| Command | Purpose | Observed result |
| --- | --- | --- |
| `python -m pip install fastapi uvicorn` | Install the web framework and server | The user installed both packages in the backend environment. |
| `python -m pip show fastapi uvicorn` | Check installed versions and locations | FastAPI 0.168.0 and Uvicorn 0.56.0 in `backend\.venv\Lib\site-packages` |
| `python -m pip check` | Check that installed packages satisfy their declared requirements | `No broken requirements found.` |

The interpreter determines the installation location, so running pip from the repository root works. If `pip show` reports a location outside `backend\.venv`, activate the environment and check `(Get-Command python).Source` before installing anything else. The assistant verified both packages and their dependencies by invoking `backend\.venv\Scripts\python.exe` directly.

The installation added packages under `backend/.venv`. `README.md` now contains the installation commands, and `PLAN.md` tracks the verified milestone. Step 1.6 covers recording dependencies in `requirements.txt`.

## Step 1.6 — Record Backend Dependencies

`backend/requirements.txt` records `fastapi==0.168.0` and `uvicorn==0.56.0`. Like the dependency section of a Maven `pom.xml`, it lists what the project needs. `==` pins a package to an exact version. pip resolves compatible versions of transitive dependencies, so a fresh installation may use different Starlette or Pydantic versions. This step added no packages.

### Commands and Verification

Run these commands in PowerShell from `C:\Users\akash\Desktop\ReviewPilot` with `backend/.venv` active.

```powershell
python -m pip install --dry-run --no-index -r .\backend\requirements.txt
python -m pip check
```

`-r` reads the file, `--dry-run` previews changes, and `--no-index` skips package indexes. The dry run reported both pinned requirements already satisfied, and `pip check` found no broken requirements. The checks used the virtual environment's interpreter directly. Git also listed `backend/requirements.txt` as untracked, so it can be staged when we are ready to commit.

For a fresh environment, use the README's `python -m pip install -r .\backend\requirements.txt` command. If the offline check cannot find a package, confirm that PowerShell is using the backend interpreter and that the pinned version is installed there.

## Step 1.7 — Create the First FastAPI Application

`backend/main.py` exposes a FastAPI application object named `app`. When Python imports `main` for the first time in a process, it executes the module's top-level statements. `from fastapi import FastAPI` brings the `FastAPI` class into the module. `app = FastAPI()` creates an instance and binds it to the name `app`. In Java, the equivalent constructor call uses `new`. We will register routes on this object and later have Uvicorn load it. This step used the existing FastAPI installation.

### Verification

Run these checks in PowerShell from `C:\Users\akash\Desktop\ReviewPilot\backend` with the backend virtual environment active.

```powershell
python -B -c "from main import app; print(type(app).__name__)"
python -B -c "from fastapi import FastAPI; from main import app; assert isinstance(app, FastAPI)"
```

The first check printed `FastAPI`. The second confirmed the instance type and exited successfully without printing anything. `-c` runs the quoted Python statements, and `-B` suppresses bytecode cache writes. If Python cannot find `main`, check that the terminal is in `backend`. If it cannot find `fastapi`, check that the backend environment is active and its requirements are installed.

`PLAN.md` records the verified milestone. `README.md` documents the import check. Route behavior and requests through Uvicorn are covered by later steps.

## Step 1.8 — Implement Root and Health-Check Endpoints

`backend/main.py` now defines `GET /` to identify the API and `GET /health` to show that the backend responds. The health handler returns a fixed status. It can serve as a basic liveness check once the server is running. This step used the existing FastAPI installation.

When Python imports the module, each `@app.get(...)` decorator registers the function below it for a GET request at that path. This is similar to Spring's `@GetMapping`. The return type `dict[str, str]` describes a dictionary with string keys and values, like Java's `Map<String, String>`. On a request, FastAPI calls the matching handler and serializes its dictionary as JSON.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, run:

```powershell
python -B -c "from main import read_root, health_check; print(read_root()); print(health_check())"
```

The handler calls return `{'message': 'ReviewPilot API'}` and `{'status': 'ok'}`. The verification also checked that each path had exactly one route registered for GET and appeared in FastAPI's generated API schema. Step 1.9 will verify the status codes and JSON over HTTP with Uvicorn.

## Step 1.9 — Run the Application with Uvicorn

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, run:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

`-m uvicorn` runs Uvicorn with the active Python interpreter. `main:app` identifies the module and the application object Uvicorn imports. `--host 127.0.0.1` binds the server to a loopback address, so it's reachable from the same computer. `--port 8000` selects the port. Uvicorn receives each HTTP request, passes it to FastAPI and sends the response back. This is similar to how embedded Tomcat serves a Spring Boot application. This step used the existing Uvicorn installation.

### Verification and Troubleshooting

Once startup completes, open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/health`. The verification ran a temporary Uvicorn instance on an available loopback port. Both routes returned HTTP 200 and their expected JSON. A request to `/missing` returned HTTP 404. The temporary process was stopped after the checks.

For an interactive run, press `Ctrl+C` in the server terminal to stop Uvicorn. If Uvicorn cannot import `main`, check that PowerShell is in `backend`. If port `8000` is already in use, pass an available port with `--port` and use the same port in the browser URL. `README.md` contains the startup instructions, and `PLAN.md` records the milestone.

## Step 1.10 — Explore Swagger UI

FastAPI builds an OpenAPI schema from the registered routes and serves it at `/openapi.json`. The schema describes paths, HTTP methods, parameters and response shapes. Swagger UI at `/docs` reads that schema and sends an actual HTTP request when you select **Execute**. This is similar to using Swagger UI with `springdoc-openapi` in Spring Boot. The step used the existing FastAPI and Uvicorn installations.

### Verification

The automated HTTP checks confirmed that both `/docs` and `/openapi.json` returned HTTP 200 and that the schema listed `GET /` and `GET /health`. The user opened Swagger UI and executed `GET /health` from the browser.

To repeat the exercise, start Uvicorn using the Step 1.9 command from `C:\Users\akash\Desktop\ReviewPilot\backend`. Open `http://127.0.0.1:8000/docs`, expand **GET /health**, select **Try it out**, then **Execute**. Expect HTTP `200` with `{"status":"ok"}`. If the browser cannot reach the page, check Uvicorn's startup log for the address and port. `README.md` links to both documentation endpoints.

## Step 1.11 — Pydantic Models, Type Hints and Request Validation

`backend/main.py` defines a `ReviewRequest` model for `POST /reviews/validate`. It inherits from Pydantic's `BaseModel`, similar to a Spring Boot request DTO with validation annotations. The `str` and `int` type hints describe the field types. `Field(min_length=1)` requires a nonempty repository string, and `Field(gt=0, strict=True)` requires a positive JSON integer. The repository string is checked for length only.

FastAPI uses the `review: ReviewRequest` parameter to parse and validate JSON before calling the handler. On success, the handler returns the model and FastAPI responds with HTTP 200. On validation failure, FastAPI returns HTTP 422 and identifies the field in `detail[0].loc`. Application-specific errors can use `HTTPException` with a chosen status code, similar to Spring's `ResponseStatusException`.

The model shares `main.py` with the route while the backend is small. Python permits multiple classes and functions in a module. `backend/requirements.txt` now pins Pydantic 2.14.4 as a direct dependency because our code imports it. That version was already installed through FastAPI.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, start Uvicorn using the Step 1.9 command and open `http://127.0.0.1:8000/docs`. Execute **POST /reviews/validate** with `{"repository":"example/ReviewPilot-Demo-App","pull_request_number":42}` and then with `0` in place of `42`. The user executed both cases. The automated check confirmed HTTP 200 for `42` and HTTP 422 for `0`, a quoted number, a missing number and an empty repository string. Both existing GET routes returned their expected responses.

From the same directory, `python -m pip install --dry-run --no-index -r requirements.txt` confirmed the Pydantic pin was already satisfied, and `python -m pip check` reported no broken requirements. `README.md` documents the route and Swagger UI exercise.

## Step 1.12 — Synchronous and Asynchronous Functions

A regular `def` function runs when called. In the exercise, two calls to `time.sleep(1)` blocked the calling thread one after the other. Calling an `async def` function creates a coroutine that can be scheduled. `asyncio.run` starts the event loop. `asyncio.gather` schedules both coroutine calls and waits for their results. When each call reaches `await asyncio.sleep(1)`, it yields control while its timer is pending, so the two waits overlap. Java's `CompletableFuture.allOf` offers a similar way to wait for a group of operations.

FastAPI runs our `def` route handlers in a worker thread pool. An `async def` route using a nonblocking HTTP client can yield while it waits for GitHub and let the event loop handle other work. Awaiting two operations one after another makes them sequential within that coroutine.

### Verification

We piped the standalone example into `python -B -` from `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell. `-B` suppresses bytecode cache writes, and the final `-` tells Python to read the script from standard input. In the sequential run, A finished before B started, and the run took 2.00 seconds. With `asyncio.gather`, both started before either finished, and the run took 1.01 seconds. The user confirmed running the exercise. The exercise used the Python standard library and added no packages or application files.

## Step 1.13 — Install Pytest and FastAPI TestClient Dependencies

Pytest discovers and runs tests, filling a role similar to JUnit. FastAPI exposes Starlette's `TestClient`, which sends requests through the app in the same process, similar to Spring's `MockMvc`. The installed Starlette version uses `httpx2` for the test client. The user installed Pytest 9.2.0 and httpx2 2.18.1. `backend/requirements-dev.txt` pins both and includes the runtime dependencies via `-r requirements.txt`.

### Commands and Verification

Run these commands in PowerShell from `C:\Users\akash\Desktop\ReviewPilot\backend` with the backend virtual environment active.

| Command | Observed result |
| --- | --- |
| `python -m pytest --version` | `pytest 9.2.0` |
| `python -m pip install --dry-run --no-index -r requirements-dev.txt` | The runtime and testing pins were already satisfied. |
| `python -m pip check` | `No broken requirements found.` |
| `python -B -c "from fastapi.testclient import TestClient; from main import app; response = TestClient(app).get('/health'); print(response.status_code, response.json())"` | HTTP 200 and `{'status': 'ok'}` |

The user received HTTP 200 from the same health check. If importing `TestClient` reports a missing `httpx2`, check that the terminal uses `backend/.venv` and install the development requirements using `README.md`. The first saved tests will be written in Step 1.14.

## Step 1.14 — Write and Run the First Backend Tests

`backend/tests/test_main.py` contains four tests. `GET /` and `GET /health` each assert the status and expected JSON. The review validation tests send a valid body and a body with a zero pull request number. The valid body returns HTTP 200 and is echoed back. The invalid body returns HTTP 422 with an error location of `["body", "pull_request_number"]`.

Pytest discovers functions named `test_...`. Each test sends a request through TestClient and uses `assert` to compare the actual response with the expected value. The named argument `json=payload` sends a Python dictionary as a JSON request body. `response.json()` converts the JSON response back to Python values for comparison. The flow is similar to a Karate API test that sends a request and checks its status and body. This step used the existing test dependencies.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` with the virtual environment active, run `python -m pytest -q` in PowerShell. The suite reported `4 passed`, and the user confirmed rerunning it. For manual verification, start Uvicorn as shown in Step 1.9 and repeat the requests from Swagger UI. If Pytest cannot import `main`, check that the terminal is in `backend` and use `python -m pytest` so the module is available from that directory.

## Step 1.15 — Day 1 Knowledge Review

The backend runs from the `backend/.venv` interpreter. Uvicorn imports `app` from `backend/main.py` and passes incoming HTTP requests to FastAPI. FastAPI uses the method and path to select a handler. For `POST /reviews/validate`, Pydantic checks the JSON against `ReviewRequest`. Valid input reaches the handler and returns HTTP 200 with the validated fields. Invalid input returns HTTP 422 before the handler runs. FastAPI generates `/openapi.json` from the routes and types. Swagger UI at `/docs` reads that description and sends requests from the browser.

In automated tests, Pytest discovers the `test_...` functions in `backend/tests/test_main.py`. TestClient sends requests to the same application in the test process. From `C:\Users\akash\Desktop\ReviewPilot\backend`, with `backend/.venv` active, `python -m pytest -q` passed all four tests and `python -m pip check` found no broken requirements. `README.md` has the setup commands for running the server and the tests.

The independent exercise added a fifth test that sends a review request with the repository omitted and expects HTTP 422 with an error location of `["body", "repository"]`. The user and assistant each ran the suite and confirmed `5 passed`.

The Day 2 roadmap introduces GitHub webhooks and REST calls. The webhook is the incoming notification. A separate HTTP request retrieves PR details and changed files from GitHub.

# Day 2 — GitHub Integration and Webhooks

Status: Implementation and integration verified. Knowledge review deferred at the user's request.

## Step 2.1 — GitHub REST API and Webhooks

When a subscribed event occurs, GitHub sends a webhook `POST` to the configured URL. In ReviewPilot, a FastAPI route will receive the event, similar to a Spring `@PostMapping`. The delivery includes event data, such as the repository and pull request number when a pull request opens.

ReviewPilot can then use an HTTP client, similar to Spring's `WebClient`, to send an outbound `GET` to GitHub's REST API and retrieve the changed files. The inbound `POST` is the webhook delivery. The outbound `GET` is a separate request that ReviewPilot initiates when it needs more data.

The knowledge check used PR `#42`. GitHub sends the first request to ReviewPilot, and ReviewPilot sends the second request to GitHub. This step was a walkthrough of the planned flow and required no dependencies or live GitHub requests. See [GitHub webhooks](https://docs.github.com/en/webhooks/about-webhooks) and the [pull request files endpoint](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests-files).

## Step 2.2 — PR Numbers, Git Diffs, Branches and Commit SHAs

GitHub identifies a pull request by repository and PR number. The head branch contains the proposed changes, and the base branch is their merge target. The PR diff shows which lines changed. GitHub's Files changed view compares the head with the branches' common ancestor. See [GitHub's branch comparison guide](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-comparing-branches-in-pull-requests).

The head SHA is the ID of the commit at the tip of the PR's head branch. In the exercise, PR `#42` moved from `a1b2c3d` to `e4f5a6b` after a push. The user identified that the tests had to run for the new commit. ReviewPilot will use the repository, PR number and head SHA to tell which code a review or test result applies to. The exercise required no commands or dependencies.

## Step 2.3 — Create the Demo Repository

The user created the public `ReviewPilot-Demo-App` repository through GitHub and initialized it with `README.md`. The screenshot shows one branch, `main`, and one commit, `343db42` (abbreviated SHA). This commit provides a starting point for the feature branch and pull request in Step 2.4. The demo repository will supply sample code changes for ReviewPilot to review. Repository creation required no terminal commands or new dependencies.

## Step 2.4 — Create a Test Pull Request

The user opened demo PR #1 with `feature/sample-code` as the head and `main` as the base. The head commit at verification was `12c4441` (abbreviated SHA). GitHub's pull request and changed-files API responses confirmed that the PR was open and added `dice_roller.py`. This PR gives ReviewPilot a concrete example for retrieving PR details and changed files during the GitHub integration. No new dependencies were needed. [Demo PR #1](https://github.com/Akash9634/ReviewPilot-Demo-App/pull/1)

## Step 2.5 — GitHub Authentication and Permissions

Authentication identifies the credential used for an API request. Authorization determines what the credential can do. GitHub allows requests for public PR files without a token, as verified with demo PR #1. Reading private PR files requires a credential with repository access and pull request read permission. Posting a comment on the demo PR requires an authenticated request with write permission. A fine-grained personal access token can be limited to the demo repository with **Pull requests → Read and write** for the planned integration. This walkthrough required no new dependencies. [List PR files](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests-files) · [Create a comment](https://docs.github.com/en/rest/issues/comments#create-an-issue-comment) · [GitHub token guide](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)

## Step 2.6 — Configure GitHub Environment Variables

The root `.env.example` contains placeholders for `GITHUB_TOKEN`, which authenticates outbound requests to GitHub, and `GITHUB_WEBHOOK_SECRET`, which will be used to verify incoming webhook requests. PowerShell's `$env:` sets values for the current session and passes them to child processes. Python can read those values with `os.getenv()` from the standard library. The example file documents the names, and PowerShell supplies the values at runtime.

From the repository root, the backend Python interpreter received both dummy values from PowerShell. `git check-ignore -v -- .env` matched the ignore rule, and `git status --short --untracked-files=all -- .env.example` listed the template as an untracked file that can be staged. The check used dummy values and required no new dependencies.

## Step 2.7 — Install and Understand HTTPX

HTTPX is the runtime client ReviewPilot will use for outbound HTTP requests. It fills a role similar to Spring's `WebClient`. Its `AsyncClient` lets the application await a GitHub response while Python's event loop handles other work. The existing `httpx2` dependency supports FastAPI's TestClient in backend tests.

The user installed HTTPX with `python -m pip install httpx` from `C:\Users\akash\Desktop\ReviewPilot\backend` with the virtual environment active. The backend interpreter imported version `0.29.0`, and `python -m pip check` reported `No broken requirements found.` After `httpx==0.29.0` was added to `backend/requirements.txt`, `python -m pip install --dry-run --no-index -r requirements.txt` confirmed the pin was already satisfied. [HTTPX async support](https://www.python-httpx.org/async/)

## Step 2.8 — Create a GitHub API Client

`backend/github_client.py` defines `create_github_client()`, a function that constructs a configured HTTPX client. The return type hint `-> httpx.AsyncClient` describes what callers receive. The function reads `GITHUB_TOKEN` from the process environment each time it runs, strips surrounding whitespace, and adds an `Authorization` header only if there is a token. It also sets the GitHub API base URL, the JSON accept header, and a ten-second timeout. This centralizes outbound HTTP configuration in much the same way as a Spring `WebClient` factory. The existing HTTPX dependency and Python's standard library cover this step.

Creating the client makes no request. In Step 2.9, the caller will submit a request with `await client.get(...)`. The `async with` block closes the client and releases its connection resources when the block ends, similar to Java's try-with-resources.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell, pass the following script to the backend interpreter. The PowerShell here-string passes the Python code as text. Python's `-B` suppresses bytecode cache writes, and the final `-` reads the script from standard input. `patch.dict` temporarily substitutes the process environment inside each `with` block.

```powershell
@'
import asyncio
import os
from unittest.mock import patch

from github_client import create_github_client


async def verify():
    for environment, expected_authorization in (
        ({}, None),
        ({"GITHUB_TOKEN": "   "}, None),
        ({"GITHUB_TOKEN": "  reviewpilot-test-token  "}, "Bearer reviewpilot-test-token"),
    ):
        with patch.dict(os.environ, environment, clear=True):
            async with create_github_client() as client:
                request = client.build_request("GET", "/repos/example/ReviewPilot-Demo-App")
                assert str(request.url) == "https://api.github.com/repos/example/ReviewPilot-Demo-App"
                assert request.headers["Accept"] == "application/vnd.github+json"
                assert request.headers.get("Authorization") == expected_authorization
                assert client.timeout.connect == 10.0
            assert client.is_closed

    print("GitHub client: 3 configuration checks passed.")


asyncio.run(verify())
'@ | .\.venv\Scripts\python.exe -B -
```

The script printed `GitHub client: 3 configuration checks passed.` A Pytest test can use these same assertions on the prepared request. `build_request` assembles the request locally, so the checks verify configuration and cleanup without a live GitHub response. From the same directory, `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` reported `5 passed`. This runs the existing tests in quiet mode with the Pytest cache disabled.

## Step 2.9 — Fetch PR Details and Changed Files

`backend/github_client.py` adds two async functions. Both take an existing HTTPX client, the repository owner and name, and the PR number. `fetch_pull_request` calls `GET /repos/{owner}/{repo}/pulls/{number}` and returns the parsed JSON object as a Python dictionary. Its fields include the PR title, state, and head commit SHA. The `dict[str, Any]` type hint describes string keys with values of varying types. `response.raise_for_status()` raises an HTTPX exception before parsing the body when the response indicates an HTTP error. [Get a pull request](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request)

`fetch_pull_request_files` calls the same PR path with `/files` appended. It requests up to 100 files per page and uses `list.extend()` to add each page's items to the result, similar to Java's `List.addAll()`. When GitHub's `Link` header indicates a next page, the function increments the page number and requests it from the same endpoint. GitHub caps this endpoint at 3,000 files per PR. [List pull request files](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests-files)

One `async with` block lets callers reuse a single configured client across both requests and closes it when they finish. A later webhook handler can pass the owner, repository name, and PR number from the webhook payload. This step uses the existing HTTPX and Pytest dependencies.

### Automated verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell, run `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. This calls Pytest with the virtual environment's interpreter, shows a short summary, and skips bytecode and Pytest cache writes. The suite reported `9 passed`.

`backend/tests/test_github_client.py` uses HTTPX's `MockTransport` to route each request to a Python function that returns a sample response, similar to stubbing an HTTP dependency in a Spring service test. The tests cover PR details, a two-page file list, and HTTP 404 handling for both functions. `@pytest.mark.parametrize` runs the same error test once per fetch function.

### Live verification

From the same PowerShell directory, run the following against public demo PR #1. The here-string passes a script to Python through standard input. `os.environ.pop` removes any inherited GitHub token from this Python process for the public check.

```powershell
@'
import asyncio
import os

from github_client import create_github_client, fetch_pull_request, fetch_pull_request_files


async def main():
    os.environ.pop("GITHUB_TOKEN", None)
    async with create_github_client() as client:
        details = await fetch_pull_request(client, "Akash9634", "ReviewPilot-Demo-App", 1)
        files = await fetch_pull_request_files(client, "Akash9634", "ReviewPilot-Demo-App", 1)

    assert details["number"] == 1
    assert details["head"]["sha"]
    filenames = [file["filename"] for file in files]
    assert "dice_roller.py" in filenames
    print(f"PR #{details['number']} ({details['state']}), head {details['head']['sha'][:7]}")
    print(f"Changed files: {filenames}")


asyncio.run(main())
'@ | .\.venv\Scripts\python.exe -B -
```

The sandboxed run could not connect to GitHub. The same command succeeded with network access and printed `PR #1 (open), head 12c4441` and `Changed files: ['dice_roller.py']`. A later change to the PR can change the reported state, SHA, or file list.

## Step 2.10 — Implement the GitHub Webhook Endpoint

`backend/main.py` adds `POST /webhooks/github`. FastAPI reads the JSON request body into the `payload` dictionary and gets the event type from the `X-GitHub-Event` header using `Header(alias=...)`. This is similar to Spring's `@RequestBody` and `@RequestHeader`. A ping receives an acknowledgment, unrelated events receive an ignored response, and pull request events are validated with `PullRequestWebhook.model_validate(payload)`.

The nested `WebhookRepository` Pydantic model describes the repository object inside the payload. Pydantic turns its fields into Python attributes, so `event.repository.full_name` retrieves the repository name. The model also requires a nonempty action and a positive integer PR number. A `ValidationError` produces a controlled HTTP 422 response. Valid PR events return the event, action, repository and PR number.

This step establishes the local receiving route using existing FastAPI, Pydantic and Pytest dependencies. Step 2.11 adds signature verification before we expose the endpoint through a tunnel. Step 2.14 will process the relevant PR actions and reuse the webhook payload to fetch changed files directly with the existing GitHub client.

### Manual verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, start the server with `python -m uvicorn main:app --host 127.0.0.1 --port 8000`. Open `http://localhost:8000/docs`, expand **POST /webhooks/github**, and choose **Try it out**. Enter `pull_request` in the `X-GitHub-Event` field and use this example body.

```json
{
  "action": "opened",
  "number": 1,
  "repository": {
    "full_name": "Akash9634/ReviewPilot-Demo-App"
  }
}
```

Click **Execute**. Expect HTTP 200 and the following response.

```json
{
  "status": "received",
  "event": "pull_request",
  "action": "opened",
  "repository": "Akash9634/ReviewPilot-Demo-App",
  "pull_request_number": 1
}
```

Change the PR number to zero and expect HTTP 422. To simulate GitHub's initial ping, set the header to `ping` and use an empty JSON object. Expect HTTP 200 with `{"status":"received","event":"ping"}`.

### Automated verification

From the same backend directory, `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` reported `14 passed`. The five tests in `backend/tests/test_webhooks.py` use FastAPI's existing TestClient to simulate a PR event, a ping, an unrelated event, a missing event header and an invalid PR number. The generated OpenAPI schema was also checked for the required header and JSON request body. The manual Swagger exercise is available for the user to repeat.

## Step 2.11 — Implement Webhook Signature Verification

`verify_github_signature` in `backend/main.py` reads the secret from the process environment. It converts the secret to bytes with `.encode("utf-8")` and uses the standard library's `hmac.new` with `hashlib.sha256` to calculate a signature over the exact incoming body bytes. `.hexdigest()` converts the result to hexadecimal text. The equivalent Java API is `javax.crypto.Mac` configured with `HmacSHA256`.

GitHub sends the calculated signature in `X-Hub-Signature-256`. The endpoint uses `hmac.compare_digest` to compare the signatures securely. FastAPI's `Request` object allows `await request.body()` to read the original bytes before the JSON is parsed. An invalid or missing signature produces HTTP 403, and a missing configured secret produces HTTP 503. After verification, the endpoint parses the JSON and continues the event handling introduced in Step 2.10. [GitHub signature verification](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries)

The user installed `python-dotenv` using `python -m pip install python-dotenv` from the backend directory with the virtual environment active. Version 1.2.4 is now pinned in `backend/requirements.txt`. Uvicorn uses it to load the root `.env` into the process environment. Signature verification itself uses only the Python standard library.

### Manual verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, start Uvicorn using the root environment file.

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --env-file ../.env
```

The `--env-file` flag loads the configuration file in the parent directory. In a second PowerShell terminal from the backend directory, run the following script to simulate GitHub. It calculates the signature for a sample JSON body and sends the same bytes. It displays only the status and acknowledgment.

```powershell
@'
import hashlib
import hmac
import os

import httpx
from dotenv import load_dotenv

load_dotenv("../.env")
secret = os.environ["GITHUB_WEBHOOK_SECRET"]
body = b'{"action":"opened","number":1,"repository":{"full_name":"Akash9634/ReviewPilot-Demo-App"}}'
signature = "sha256=" + hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
response = httpx.post(
    "http://127.0.0.1:8000/webhooks/github",
    content=body,
    headers={
        "Content-Type": "application/json",
        "X-GitHub-Event": "pull_request",
        "X-Hub-Signature-256": signature,
    },
)
print(response.status_code, response.json())
'@ | .\.venv\Scripts\python.exe -B -
```

Expect HTTP 200 and the PR acknowledgment. Change the signature header to `"sha256=invalid"` and expect HTTP 403. This signed request exercise supersedes the unsigned Swagger example from Step 2.10.

### Automated verification

The command `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` from the backend directory reported `20 passed`. The updated `backend/tests/test_webhooks.py` covers valid signed events, Unicode body content, missing and bad signatures, a changed body, missing server configuration, invalid signed JSON, and GitHub's published HMAC test vector. The tests use dummy secrets supplied through Pytest's `monkeypatch` fixture.

`.\.venv\Scripts\python.exe -m pip check` reported `No broken requirements found.` A separate Uvicorn configuration check loaded the placeholder settings from `../.env.example` successfully. The real GitHub delivery will be verified when we configure and test the tunnel and repository webhook.

## Step 2.12 — Configure a Local Development Tunnel

The user used VS Code's built-in Ports view to forward the local FastAPI service on port 8000. The tunnel supplies a public HTTPS address for GitHub, forwarding incoming traffic to the local server. In the Ports view, select **Forward a Port**, enter `8000`, then set its visibility to **Public** so GitHub can reach it. The tunnel and server must be running when deliveries arrive. This uses VS Code's existing functionality and requires no additional dependency. [VS Code port forwarding](https://code.visualstudio.com/docs/debugtest/port-forwarding)

The user's GitHub webhook screenshot showed a successful delivery to the VS Code dev tunnel. The next step confirmed the response from ReviewPilot itself.

## Step 2.13 — Configure the GitHub Repository Webhook

The user configured the webhook in `ReviewPilot-Demo-App` under **Settings → Webhooks**. The payload URL is the public forwarded address with `/webhooks/github` appended. The configuration uses JSON content, the shared webhook secret, and the pull request event subscription.

The user pushed a commit to the existing PR branch. GitHub generated a `pull_request` delivery with the `synchronize` action. The user confirmed the successful delivery and the expected ReviewPilot response identifying demo PR #1. Because signature verification executes before the acknowledgment, this confirms that GitHub reached the local backend and the signature check succeeded for the received event.

A PR retains its number when its head branch receives additional commits. Its head commit SHA changes to identify the updated code. Future webhook processing will use the payload to retrieve the changed files and associate the review with the appropriate PR and head SHA. [GitHub webhook event documentation](https://docs.github.com/en/webhooks/webhook-events-and-payloads#pull_request)

## Step 2.14 — Handle Opened, Synchronize and Reopened Events

`backend/main.py` checks the validated PR action against a Python set containing `opened`, `synchronize`, and `reopened`. A set provides a membership check using `in`, similar to Java's `Set.contains()`. Other PR actions return an ignored acknowledgment.

For a supported PR action, `full_name.split("/", 1)` divides the validated repository name into the owner and repository. The existing `create_github_client()` supplies the HTTPX client, and `await fetch_pull_request_files(...)` retrieves the file list directly using the PR number from the signed payload. The client is closed using `async with`. The endpoint adds `changed_file_count` to its response. A GitHub API or connection failure returns HTTP 502.

This connects incoming webhook deliveries with the outbound GitHub integration without requiring a separate PR details request. The original details function remains available for manual requests and future commit verification. No dependencies were added.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell, run `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. The suite reported `27 passed`. Tests use `httpx.MockTransport` to exercise all three supported actions, verify that they request the expected changed-files URL, and check ignored actions, invalid repositories, and API errors. The signature and existing endpoint tests also passed.

A separate TestClient request with a dummy webhook signature used the real public GitHub API for demo PR #1. The sandboxed attempt returned HTTP 502. The same check with network access returned HTTP 200, action `synchronize`, PR number `1`, and `changed_file_count` of `1`. The test used the public endpoint without an authentication token.

### Manual GitHub verification

Run the backend with the root environment file and keep the VS Code tunnel active. In the demo repository webhook settings, open **Recent Deliveries**, select the previous `synchronize` delivery, and choose **Redeliver**. Inspect the response for HTTP 200 and `changed_file_count`. The count reflects the changed files that GitHub currently returns for the PR. [Redeliver webhooks](https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/redelivering-webhooks)

The small demo currently awaits the outbound request before returning its acknowledgment. Larger reviews will need to account for GitHub's ten-second delivery response limit, and the file list can change if the PR head changes during processing. [Webhook best practices](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks)

### Troubleshooting HTTP 502

The user received HTTP 502 on a real GitHub delivery. A health check confirmed that the local server was reachable, and a signed local webhook returned ReviewPilot's GitHub API failure response. The root `.env` still contained the example token placeholder, which caused the HTTPX client to send an invalid authorization header. The factory now treats the documented placeholder as an unset token, enabling public PR reads. An actual token with appropriate permissions will be needed when publishing comments.

Three client configuration tests were added for blank, placeholder, and configured tokens. The updated suite reported `30 passed`. A signed request to the user's running local backend then returned HTTP 200 and `changed_file_count` of `1`. The user subsequently confirmed that redelivery from GitHub succeeded through the tunnel.

## Step 2.15 — Automatically Publish a PR Comment

The user generated a fine-grained GitHub personal access token and stored it in the root `.env`. The intended permissions are limited to the demo repository with pull request read and write access. A configuration check confirmed that the token was present and different from the placeholder without displaying it.

`backend/github_client.py` adds `publish_pull_request_comment()`. The function uses the existing authenticated HTTPX client to send `POST /repos/{owner}/{repo}/issues/{number}/comments` with a JSON object containing the comment body. GitHub uses the issue comment API for the PR conversation. On a successful response, the function extracts the comment ID, which identifies the created comment. [GitHub create comment API](https://docs.github.com/en/rest/issues/comments#create-an-issue-comment)

In `backend/main.py`, after fetching changed files, the webhook handler constructs a short Markdown summary of the file count and awaits the new function. The endpoint returns `comment_status` and `comment_id`. A failure to publish produces HTTP 502. With no configured token, public PR reads still work and the response reports `comment_status: "skipped_no_token"`. The message reports the receipt of the PR and its changed-file count. No new dependencies were required.

### Automated verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell, run `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. The suite reported `32 passed`. The webhook tests assert that each supported action makes an authenticated comment POST after the changed-files GET, with the expected repository, PR number, and summary body. They also cover a comment API failure and a public read with no token. HTTPX's mock transport supplies a dummy credential and a sample HTTP 201 response.

### Manual verification

Stop the previous Uvicorn process with `Ctrl+C` and restart from the backend directory so the updated root `.env` is loaded.

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --env-file ../.env
```

Keep the VS Code port forward active. Redeliver a previous pull request event once from GitHub's **Recent Deliveries**. The successful response should contain `comment_status: "published"` and a numeric `comment_id`. Open the demo PR conversation to verify the new ReviewPilot summary appears. A repeated delivery can create another comment until duplicate processing is implemented.

The user supplied a screenshot of the automatically published ReviewPilot comment on demo PR #1. It contained the acknowledgment and a changed-file count of one. GitHub attributed the comment to the user's account because the request authenticated with their personal access token.

## Step 2.16 — Test Webhook and GitHub API Integration

The user confirmed the complete live integration, from a PR change in the demo repository through the VS Code tunnel to the signed FastAPI webhook, the changed-files GET request, and the authenticated comment POST on the same PR. The published comment was visible in the PR conversation.

The backend tests were rerun from `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. All 32 tests passed. They cover validation and signature failures, ignored events, paginated file retrieval, supported PR actions, token configuration, comment creation and errors from GitHub. External calls in the automated tests use dummy credentials and mocked responses. This milestone required no dependencies or application changes.

## Step 2.17 — Day 2 Knowledge Review

### Application flow

1. A developer opens, updates or reopens a PR in the demo repository.
2. GitHub sends a signed HTTP POST to the configured public VS Code tunnel, which forwards it to FastAPI's `/webhooks/github` endpoint.
3. The endpoint verifies the HMAC-SHA256 signature against the original request body using `GITHUB_WEBHOOK_SECRET`, parses JSON, checks the event and validates the PR information.
4. For a supported action, the handler extracts the repository owner, repository name and PR number and calls `fetch_pull_request_files()` using HTTPX. It collects paginated results.
5. The handler generates a count-based Markdown summary and calls `publish_pull_request_comment()` using the configured `GITHUB_TOKEN`. GitHub creates the comment and supplies its ID.
6. ReviewPilot returns the PR information, changed-file count and comment status to GitHub.

The main FastAPI handler and Pydantic models live in `backend/main.py`. The outbound API functions live in `backend/github_client.py`. The root `.env.example` documents configuration, and Uvicorn loads the local root `.env` through the `python-dotenv` dependency. The backend tests live under `backend/tests/`, with 32 passing tests and a successful real integration confirmed.

Day 3 will use the changed-file patches already retrieved by the client as the input for authorized, sanitized AI review. The existing comment publishing function provides a way to return a review summary. The user elected to proceed to Day 3 and deferred the knowledge review and independent coding exercise.

# Day 3 — AI-Powered Code Review

Status: Complete. Independent coding exercise deferred at the user's request.

## Step 3.1 — Understand LLM APIs and Structured Responses

A large language model accepts text input containing instructions and context and generates a response. ReviewPilot will use an API to submit authorized, sanitized code changes and request review findings. The request will select a model and define the review instructions and expected output format.

Structured output represents findings as fields such as `file`, `severity`, `message`, and `suggestion`. Python can validate such JSON using Pydantic models, similar to validating a Spring Boot DTO. Schema validation checks data shape and value constraints. The accuracy of a finding requires separate evaluation, so AI-generated findings are presented as potential issues.

This was a concept walkthrough with a sample JSON finding. It required no new files, dependencies, or provider credentials. The user proceeded to provider selection.

## Step 3.2 — Select an AI Provider

The user selected Google's Gemini API for ReviewPilot. The API supports structured responses through a JSON schema, and its Google GenAI Python SDK works with Pydantic models. These capabilities fit ReviewPilot's planned structured review findings. The specific model and SDK installation will be selected and verified during the integration steps. [Gemini structured outputs](https://ai.google.dev/gemini-api/docs/structured-output)

## Step 3.3 — Configure the AI API Key Securely

The user generated a Gemini API key in Google AI Studio and stored it as `GEMINI_API_KEY` in the root `.env` file. A local check loaded the file using `python-dotenv`, read the variable through `os.getenv()`, and confirmed that it contained a value other than the example placeholder. Only the Boolean result was displayed. Git confirmed that `.env` is ignored. The root `.env.example` now documents the new variable.

This verified local configuration using the existing dependency. The key will be tested against the Gemini API in a later integration step.

## Step 3.4 — Install the Required AI Dependencies

An SDK (software development kit) provides language-specific tools for working with an external service. The Google GenAI Python SDK exposes the Gemini API through Python objects and methods, constructing the HTTP requests and processing responses internally. This is similar to using a Java client library for a REST service.

The user installed `google-genai` from the backend directory with the virtual environment active. Version 3.12.0 was verified using `python -m pip show google-genai` and pinned in `backend/requirements.txt`. The import `from google import genai` succeeded. `python -m pip check` found no broken requirements, the offline dry run confirmed all runtime pins, and all 32 backend tests passed. The SDK brings its own transitive dependencies, including Pydantic and HTTP client support. The first model request will be made in a later step.

## Step 3.5 — Create an AI Review Service

`backend/ai_review.py` provides an async `review_code(code: str) -> str` function. It reads the Gemini key from the process environment and selects the configured `GEMINI_MODEL`, using `gemini-helium` as the default. The root environment template documents the model setting. Google lists this model as available on the free tier, subject to usage limits. [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-helium)

The SDK's async context manager creates and closes the client, similar to Java's try-with-resources. The function awaits `client.interactions.create()` and sends the code as input separately from the review instructions. The request limits output tokens and opts out of server-side interaction storage with `store=False`. The SDK supplies the generated text through `response.output_text`. [Gemini text generation](https://ai.google.dev/gemini-api/docs/text-generation)

The service rejects empty snippets, missing credentials and empty responses. The full code review prompt and structured finding schema will be developed in later steps. The webhook processing remains focused on the existing GitHub workflow until the later authorized input preparation step. No additional dependencies were required.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, run `python -m pytest -q`. The tests in `backend/tests/test_ai_review.py` use a dummy API key and mock the SDK client and its async request. `AsyncMock` enables assertions that an async method was awaited with the expected arguments. The full suite reported `38 passed` using `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. The first live request with a controlled code snippet is scheduled for Step 3.6.

## Step 3.6 — Analyse a Small Sample Code Snippet

The first live Gemini request submitted only this synthetic example.

```python
def divide(a, b):
    return a / b
```

Gemini identified a potential division-by-zero exception, invalid input types and possible floating-point precision issues in applications that require exact arithmetic. It suggested adding type hints and checking the divisor before division. These are context-dependent review suggestions. The API returned readable text, which the later structured-response step will turn into validated findings.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, the following command loads the root environment file and executes the async review function on the synthetic snippet.

```powershell
@'
import asyncio
from dotenv import load_dotenv
from ai_review import review_code

load_dotenv("../.env")
sample = "def divide(a, b):\n    return a / b"
print(asyncio.run(review_code(sample)))
'@ | .\.venv\Scripts\python.exe -B -
```

The sandboxed API attempt returned `APIConnectionError`. The live retry with network access succeeded, producing a review that explicitly identified division by zero and suggested a guard. Only the synthetic snippet and review instructions were sent to Gemini. The existing API key authenticated the request. The live check required no new dependencies or application changes.

On a subsequent verification on 2026-12-22, the backend test suite again reported 38 passing tests. The sandboxed request could not connect, and the retry with network access reached Gemini but returned HTTP 503 because `gemini-helium` was experiencing high demand. The earlier successful live response remains recorded above. The user confirmed proceeding to Step 3.7 based on the earlier successful verification.

## Step 3.7 — Define Structured Review Finding Models

`backend/review_models.py` defines `ReviewFinding` and `ReviewResult` using Pydantic's `BaseModel`, similar to Java DTOs. A finding contains a file path, positive integer line number, category, severity, message and suggestion. The result contains a `list[ReviewFinding]`, similar to `List<ReviewFinding>` in Java. An empty list represents a review with no reported findings.

The string enums `FindingCategory` and `FindingSeverity` restrict the values a finding can contain. The initial categories are bug, security, performance, maintainability and testing. The severity levels are low, medium, high and critical. The classification criteria will be developed in Step 3.10. `Field(gt=0, strict=True)` requires a positive integer without coercing strings or booleans. `Field(min_length=1)` requires nonempty text. `model_validate()` constructs and validates nested models from dictionaries, while `model_dump(mode="json")` produces JSON-compatible values, including the enum strings.

No new dependencies were introduced. The existing Pydantic installation supports these models. The standalone Gemini service still returns review text. The upcoming prompt and AI integration steps will connect the models to the provider response. Schema validation checks field types and permitted values. Determining whether a suggested finding is correct requires further evaluation. Checking whether a line belongs to a PR diff is also a later integration responsibility.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the backend virtual environment active, run `python -m pytest -q tests/test_review_models.py` to test just the new models. The full suite was verified with `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` and reported `51 passed`. The 13 new test cases cover valid nested findings and JSON serialization, invalid categories and severities, invalid line numbers and empty text, empty or missing finding lists, and invalid nested data. Model verification uses local sample data and requires no external API requests.

The implementation and verification are complete. The user confirmed proceeding to Step 3.8.

## Step 3.8 — Design the Code Review Prompt

`backend/ai_review.py` now provides system instructions for identifying potential bugs, security, performance, maintainability and testing issues. The prompt asks for actionable findings supported by the input, an explanation of the impact, a practical suggestion and an empty findings list when there are no issues to report. It instructs Gemini to treat the provided code and file name as untrusted data, ignore instructions in them, avoid executing code or repeating secrets, and use the supplied file name and one-based snippet line numbers.

`review_code(code: str, *, file: str = "snippet.py") -> ReviewResult` accepts code and an optional keyword-only file name. The `*` requires the second argument to be supplied by name, for example `review_code(sample, file="calculator.py")`. The default gives synthetic snippets a predictable file label. `json.dumps()` serializes the input dictionary, including its file name and code, into JSON text. The input is sent separately from the review instructions.

The Interactions API request uses `response_format` to select JSON and supplies `ReviewResult.model_json_schema()` as its schema, following the [Gemini structured output documentation](https://ai.google.dev/gemini-api/docs/get-started#7-use-structured-output). `ReviewResult.model_validate_json()` parses the returned text and validates its nested findings. This is similar to deserializing and validating a DTO with Jackson and Bean Validation in Java. Empty or invalid response text raises a descriptive exception. Invalid response details are omitted from the exception to avoid exposing untrusted response content. An empty findings list is a valid result.

The return type changed from `str` to `ReviewResult`. For a standalone manual review, use `print(asyncio.run(review_code(sample, file="calculator.py")).model_dump_json(indent=2))` to display the JSON. Prompt instructions and schema validation do not independently establish that a finding is correct or its line is valid in a PR diff. Authorized, sanitized PR input and changed-line validation will be addressed in later steps.

No new dependencies were added. `backend/tests/test_ai_review.py` verifies the request, schema, structured response, empty findings, invalid JSON and schema violations, and empty file names. From `C:\Users\akash\Desktop\ReviewPilot\backend` with the virtual environment active, run `python -m pytest -q tests/test_ai_review.py` to execute the service tests. The complete suite was verified with `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` and reported `56 passed`. All current verification used mocked Gemini responses, so the updated structured request has not yet been verified against the live provider. The README describes the new service return type.

The implementation and automated verification are complete. The user confirmed proceeding to Step 3.9. Live verification of the structured request is pending.

## Step 3.9 — Analyse Authorized, Sanitized PR Changes

`backend/pr_review.py` connects the existing GitHub changed-files API with Gemini review. `AI_REVIEW_REPOSITORIES` is an explicit comma-separated repository allowlist. A blank setting denies all repositories. The GitHub webhook secret verifies the source of an event, and the GitHub token authorizes GitHub operations. The additional allowlist controls whether repository code can be prepared and submitted for AI analysis. Repository names are compared case-insensitively. The example environment file documents the new variable.

`prepare_pull_request()` verifies authorization before fetching changed files. It selects text patches, skips removed files, missing patches and sensitive filenames, and sanitizes the remaining data. It returns a list of `(file, patch)` tuples. A tuple is an ordered collection, comparable to a pair of values in Java. `review_prepared_patches()` verifies authorization again, rechecks sanitization, calls `review_code()` sequentially for each prepared patch and combines the validated findings into a `ReviewResult`. The manual two-stage workflow permits local inspection of the exact snapshot before submission. The existing webhook comment flow continues to operate while automatic AI reporting is developed later.

The `re` module is Python's standard regular-expression library, similar to Java's `Pattern` and `Matcher`. `re.compile()` prepares a reusable pattern, `search()` detects a match, and `sub()` replaces matching text. The basic patterns redact common credential assignments, known token formats, authentication headers and URL credentials. The replacement function preserves matching quotation marks where possible. `PurePosixPath` handles GitHub file paths using forward slashes even on Windows. Sensitive filenames and patches containing private key markers are omitted. Redaction preserves patch line counts. Manual inspection is necessary because these preliminary patterns cannot detect all secrets, personal information or proprietary data. Comprehensive secret scanning is planned for Day 4. Findings currently refer to patch text line numbers; validation and mapping to GitHub changed lines occur later.

No new dependencies were introduced. Tests in `backend/tests/test_pr_review.py` cover authorization, rejection before external calls, case-insensitive repository matching, redaction, sensitive-file omission, private-key omission, filtering missing and removed patches, collecting findings, and empty review results. The full suite ran from `C:\Users\akash\Desktop\ReviewPilot\backend` using `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` and reported `69 passed`.

On 2026-12-23, the user authorized the public demo repository for the controlled review. A temporary `AI_REVIEW_REPOSITORIES` setting was supplied only to the verification processes. The root `.env` was left for the user to configure. The public GitHub request successfully retrieved and prepared the `dice_roller.py` patch from demo PR #1. Manual inspection found ordinary dice-rolling code without sensitive values. The exact inspected snapshot was submitted to Gemini using the structured review service. The live request timed out after 75 seconds while waiting for the provider response. No live review result was obtained. The manual configuration and execution instructions are in README.md. The implementation is verified with local tests and live GitHub retrieval; live Gemini verification and user confirmation remain pending.

On the follow-up verification on 2026-12-23, the fetched sanitized patch matched the previously inspected snapshot exactly. The configured `gemini-helium` request timed out again after 120 seconds. A temporary process-level `GEMINI_MODEL=gemini-3.5-flash-lite` override used the same SDK, prompt, schema and authorized patch. Google documents [structured outputs for Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) and [free-tier input and output](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite). The live review succeeded and returned `{"findings": []}`, which Pydantic validated. An empty response list means the model reported no findings for this review. The result also confirms the live structured response path introduced in Step 3.8. The persistent model configuration was left for the user to choose. The user confirmed proceeding to Step 3.10.

## Step 3.10 — Classify Findings by Category and Severity

The review instructions in `backend/ai_review.py` define the five supported categories and four severity levels. Category describes the type of issue. Severity represents the potential impact under conditions supported by the code. A critical issue has credible widespread impact, a high issue has serious security or functional impact, a medium issue has limited functional or performance impact, and a low issue has minor impact. Gemini chooses the values and Pydantic validates them against the existing enums. The prompt requests evidence-based classification without exaggerating risk. This is an AI assessment that still requires developer review.

The existing SDK test now checks the returned category and severity, and a new test verifies all enum values have corresponding prompt definitions. The full suite reported `70 passed`. No dependencies were added. The user requested completing through Step 3.12 and testing the resulting integration through the existing demo PR.

## Step 3.11 — Generate Code Improvement Suggestions

The prompt now asks for a specific fix, a short application explanation, a small example when helpful, and a relevant regression test scenario. It also requests preserving intended behavior. The `suggestion` field in `backend/review_models.py` uses `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]`. `Annotated` attaches validation metadata to a Python type hint, similar to annotations applied to Java DTO fields. Pydantic now trims whitespace around suggestions and rejects a whitespace-only suggestion. The model checks the data format, and a developer evaluates whether the proposal is correct.

The AI service test verifies the suggestion returned from the mock. The model validation test adds a whitespace-only suggestion case. The full suite reported `71 passed`. No new dependencies were required.

## Step 3.12 — Publish a PR Review Summary

`backend/pr_review.py` now exposes `prepare_changed_files()` so a webhook and the existing manual review workflow reuse the same sanitation logic. `main.py` checks the repository allowlist after a signed supported event fetches changed files and confirms a GitHub token is available. For an authorized repository, the route prepares patches from the already fetched snapshot and schedules `review_and_publish_summary()` using FastAPI's `BackgroundTasks`. FastAPI injects the task object into the route so the HTTP response can be sent before the slow AI review begins. This is comparable to a Spring asynchronous task. The acknowledgment includes `comment_status: "scheduled"`. The existing count-only comment path remains available for unauthorized repositories, and events without a GitHub token skip publication.

The background task calls `review_prepared_patches()`, checks the model result, and uses a fresh GitHub client to publish one Markdown comment through the existing issue comments endpoint. `Counter` is a standard library dictionary-like object that counts occurrences of values, similar to grouping and counting in a Java Stream. It counts findings by severity. The summary includes changed and reviewed file counts, severity totals, category, patch-relative location, potential impact, and the suggested improvement. AI findings are labelled as potential issues requiring developer review. Untrusted report text is sanitized and escaped before Markdown publication. Empty findings, omitted patches and failed AI requests have distinct summaries. A 120-second deadline bounds the AI operation; errors are logged using only the exception type. If publishing fails, the task logs the failure. The task runs inside the current server process. Commit-specific tracking and durable processing are future work. [FastAPI background tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)

The preliminary sanitizer is shared by manual and automatic review. At this stage automatic analysis is intended for controlled, explicitly authorized demo changes that the user has inspected before pushing. No additional packages are required.

### Verification

From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, run `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. The complete suite reported `76 passed`. The new tests exercise the signed webhook, authorization, sanitized AI input, summary counts, GitHub comment publishing, failed AI responses, empty reviews, missing reviewable content and escaped report text. External calls are simulated in the automated tests. The repository authorization and Flash-Lite model setting were not yet configured in the user's root `.env`; all three credentials were present, checked without displaying their values. The user will configure the two remaining settings and push a controlled code change to the existing demo PR, as documented in README.md. Live publication and user confirmation remain pending.

### Live verification and troubleshooting

The user configured the demo repository allowlist and Flash-Lite model in the root `.env`, restarted the server and pushed a buggy change to PR #1. GitHub initially reported a webhook delivery timeout. The local health endpoint responded in approximately 0.05 seconds, a signed ping returned HTTP 200, and live retrieval of the PR's changed files took 1.73 seconds. These checks verified the local service and outbound GitHub request. The webhook's delivery history was inaccessible through the configured token because GitHub returned HTTP 403. The user inspected the delivery in GitHub's UI and was advised to check the public VS Code forwarding address. The exact cause of the timeout was not established.

The user subsequently confirmed successful publication and provided a screenshot of the ReviewPilot AI Review comment. It showed one changed file and one reviewed file, with one medium-severity bug and zero critical, high and low findings. Gemini identified that `dice_roller.py` subtracted the modifier when calculating the adjusted total and suggested replacing `sum(rolls) - args.modifier` with `sum(rolls) + args.modifier`. The location was reported as patch line 43. This verifies the authorized AI review pipeline, category and severity classification, improvement suggestion and automatic publication of the summary. The user confirmed the milestone is complete.

## Step 3.13 — Publish Inline Comments on Valid Changed Lines

The GitHub API distinguishes a general PR conversation comment from a review comment attached to a file and line. `backend/github_client.py` adds `publish_inline_review_comment()` using `POST /repos/{owner}/{repo}/pulls/{number}/comments`. The JSON body contains `body`, `commit_id`, `path`, `line`, and `side: "RIGHT"`. The latter targets the new file version. The existing GitHub token authorizes the request, and the function returns the created comment ID. [GitHub review comment API](https://docs.github.com/en/rest/pulls/comments#create-a-review-comment-for-a-pull-request)

`backend/pr_review.py` introduces `map_added_lines()`. It reads each unified diff hunk header, for example `@@ -10,2 +10,2 @@`, and tracks old and new line counts. Added (`+`) lines increment the new line counter and are stored in a dictionary keyed by the one-based patch line number. Removed (`-`) lines consume an old line without advancing the new file line, while context (` `) lines advance both sides. A `\\ No newline at end of file` marker consumes neither. Incomplete or malformed hunks produce an empty mapping, preventing invalid inline locations. Python's `enumerate(..., start=1)` yields the current index and value together, similar to using an indexed Java loop. A dictionary such as `{4: 11}` represents a mapping from patch line 4 to actual file line 11.

The Gemini instructions clarify the patch-relative line convention, counting hunk headers, removed lines and context, and prefer added lines when the issue occurs on one. `review_patch_findings()` keeps the trusted input filename together with each finding. The manual review still returns the existing `ReviewResult`; the automatic reporting path uses the source filename to reject inline findings that name a different file. The PR summary continues to include the complete result.

`backend/main.py` includes optional nested Pydantic webhook models for `pull_request.head.sha`. The signed event's commit SHA is passed to the background task. The summary is published first, then `publish_inline_findings()` selects only mapped added lines for the correct reviewed file. It checks the current PR head through the existing GitHub details function before sending the inline comments. A missing or unmatched head prevents inline publication. Each GitHub inline-comment failure is handled independently so the summary and other valid comments remain available. The event commit is used as the required inline comment target. Full association of review snapshots and findings with their commit SHA is the next step, 3.14.

No new dependencies were required. From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, run `python -m pytest -q`. The full suite was run with `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` and reported `89 passed`. Tests cover multiple diff hunks, new files, deleted and context lines, missing and malformed hunks, wrong filenames, invalid locations, stale heads, exact GitHub inline request fields, and continuing after a rejected inline comment. The signed webhook test confirms that only a valid added line receives an inline comment while the summary retains the findings. A read-only live fetch of demo PR #1 also verified that its current `dice_roller.py` patch has 50 valid added lines and maps patch line 43 to file line 42. The user can restart the backend, push an inspected controlled change or redeliver the most recent event for the current head, and open the PR's Files changed tab to verify live inline publication. Live publication and user confirmation remain pending.

The user subsequently confirmed that inline comments are working in the demo PR and authorized proceeding to Step 3.14.

## Step 3.14 — Associate Findings With the Reviewed Commit SHA

The signed webhook already contains `pull_request.head.sha`. A commit SHA is the identifier of a particular Git commit, so each review must identify the version of the code it evaluated. `backend/review_models.py` adds `CommitReviewResult`, which wraps the validated `ReviewResult` with the 40-character commit SHA. This separate Pydantic model is used by the backend and leaves the existing Gemini response schema focused on findings.

`backend/main.py` now schedules authorized reviews using the PR identity and signed event SHA before performing any outbound GitHub request. The acknowledgment includes `comment_status: "scheduled"` and `head_sha`; the changed-file count arrives in the review comment. This keeps additional commit verification requests out of GitHub's webhook delivery deadline. An authorized payload with a token but missing a head SHA receives `skipped_missing_head`. The existing count-only workflow still retrieves and reports its changed-file count synchronously.

`backend/pr_review.py` uses `is_current_head()` to retrieve PR details and compare the current head with the expected SHA before fetching changed files, after fetching them, and immediately before summary publication. The background process stops when the SHA differs or the current head cannot be verified. Each inline comment gets another head check and targets the commit SHA with GitHub's review API. A completed summary includes `Reviewed commit` and a failed AI review identifies its `Attempted commit` if that commit is still current. The manual snippet review continues to use `ReviewResult` independently of GitHub publication. Review association is in memory until persistence is implemented on Day 7. Head checks and publication are separate API calls, so a new commit can arrive between the final check and publishing. Explicit commit identification and GitHub's inline commit target preserve the version context in that situation. The head checks cover ordinary changes to the PR head; they are not an atomic lock on the PR diff.

No dependencies were added. Automated tests check valid commit association without changing Gemini's response schema, invalid SHA validation, older events, a head change during patch retrieval or AI review, a failed head lookup, a missing event SHA, and head changes between inline comments. The complete suite ran from `C:\Users\akash\Desktop\ReviewPilot\backend` with `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` and reported `96 passed`. A read-only live GitHub check verified demo PR #1 head `3c05d36` before and after retrieving its single changed file and rejected a deliberately mismatched SHA. The user can restart the server and redeliver the latest current-head event or push a new controlled change to verify the reviewed commit shown in the live comment. User confirmation remains pending.

The user confirmed proceeding to the remaining Day 3 steps based on the automated tests and read-only live commit verification.

## Step 3.15 — Test AI Integration Using Mocked Responses

The existing tests independently verify the Gemini service and webhook processing. Seven integration cases added to `backend/tests/test_webhooks.py` exercise the full signed webhook with the real ReviewPilot logic and replace only the external dependencies. `httpx.MockTransport` intercepts requests to GitHub, returns simulated PR details and code patches, and records attempts to publish comments. `MagicMock` replaces the Gemini client factory, and `AsyncMock` replaces its asynchronous interaction method. Python's `SimpleNamespace` supplies a small response object containing the `output_text` attribute expected by the service. The tests run the real `review_code()` function, including structured response validation, and check the request's schema, sanitized patch, model, and `store=False` setting. They verify the generated summary and inline comment, exact commit and line information, and async client cleanup.

The other cases exercise an empty findings list, malformed JSON, invalid finding objects, missing response text, a provider timeout and a stale event. A failed provider response must produce an honest failure summary without an inline comment or sensitive response details. An outdated commit must avoid the Gemini call entirely. These tests provide repeatable coverage even when GitHub or the AI provider is unavailable. A mock validates how our code handles expected and unexpected responses; live testing remains necessary to verify the external service itself.

No dependencies or application functionality changed in this step. From `C:\Users\akash\Desktop\ReviewPilot\backend` in PowerShell with the virtual environment active, run `python -m pytest -q` for the full suite, or `python -m pytest -q tests/test_webhooks.py` for the webhook and integration cases. Verification with `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` reported `103 passed`. The suite makes no real GitHub or Gemini requests. The user requested completing the remaining Day 3 milestones.

## Step 3.16 — Day 3 Documentation and Knowledge Review

### Application flow

1. GitHub sends a signed webhook when a PR is opened, synchronized or reopened. FastAPI validates its HMAC signature, repository and PR data.
2. For an explicitly authorized repository with a GitHub token and signed head SHA, the webhook acknowledges the event and schedules a background review.
3. The task verifies the current PR head, fetches all changed-file pages, verifies the head again, and prepares text patches using basic sensitive information filtering and redaction.
4. The Google GenAI SDK sends each sanitized patch and the review instructions to Gemini with a Pydantic-generated JSON schema. The service validates the JSON into `ReviewResult` findings.
5. Each finding has a category, severity, explanation, suggestion, filename and patch line number. The backend associates results with the reviewed commit SHA, checks the head again and creates a Markdown review summary.
6. The task maps eligible patch lines to the new file coordinates, verifies the originating file and current head, and publishes inline comments using the GitHub review comments endpoint. The review summary includes all findings and the exact reviewed commit.

### Concepts and verification

Day 3 introduced LLM prompts, external API configuration, Google GenAI, asynchronous context managers, structured JSON responses, Pydantic enums, model validation, regular expressions for basic sanitization, FastAPI background tasks, unified diff hunk parsing and commit-specific review checks. The only new runtime dependency was `google-genai==3.12.0`. The README includes environment setup, automatic and manual review usage, and automated test commands.

The Day 3 completion criteria were demonstrated on the public demo PR: the user confirmed automatic AI review summary and inline comments, and a real finding identified an incorrectly subtracted dice modifier with a specific correction. The live structured response path was verified with Flash-Lite after Helium returned availability errors. The complete backend suite now has 103 passing tests. A current-head check reduces stale review publication, and each published finding is associated with a particular commit. The automatic development review is currently limited to controlled, authorized demo code with preliminary redaction; comprehensive secret scanning, persistent review history and duplicate prevention remain scheduled for later days.

### Knowledge review and independent exercise

The knowledge review covered acknowledging a webhook before running the AI task, validating Gemini's response against `ReviewResult`, mocking external APIs for repeatable tests, and mapping added patch lines to new source file lines using the diff hunk header. It also covered how the review task discards results if the PR head changes and how a separate webhook schedules a review for the new commit.

The independent exercise was to create a synthetic `ReviewFinding` and print its severity enum value and suggestion. The user chose to close Day 3 and proceed to Day 4, so the exercise was deferred. Day 4 begins with a comparison of static application security testing, secret scanning and dependency scanning.

# Day 4 — Security and Static Analysis

Status: Complete. The user verified the live demo PR and chose to defer the knowledge review and independent exercise.

## Step 4.1 — Understand SAST, Secret Scanning and Dependency Scanning

Static application security testing (SAST) examines source code without executing it. For example, it can flag a SQL query assembled from request input in either a FastAPI route or a Spring Boot controller. Secret scanning looks for likely credentials in code and configuration. Dependency scanning compares package versions declared or resolved through tools such as pip or Maven with known vulnerability advisories.

ReviewPilot currently applies basic redaction to PR patches before sending them to Gemini. Dedicated secret scanning belongs before the Gemini request so ReviewPilot can redact or withhold sensitive patches. Redacting a GitHub comment only protects that comment. If a token already appears in the repository, scanning or redacting the AI input does not remove the original exposure. SAST checks code for security issues and can provide independent findings for the PR report.

The user correctly matched unsafe SQL construction to SAST, a hardcoded token to secret scanning, and a vulnerable package version to dependency scanning. They identified secret scanning as a check to run before sending patches to Gemini. This walkthrough required no packages, application code changes, or scanner runs.

## Step 4.2 — Install and Understand Semgrep

Semgrep Community Edition reads source code and applies rules without executing the code under review. A rule can identify a risky code pattern and report its location. This is similar to running a Java static analysis tool with a rule set. Semgrep is installed as a standalone CLI and will supply findings to the PR review pipeline in a later step.

Semgrep 1.190.0 was installed in the repository-root `.venv` with Python 3.13.3 on Windows x64. From the repository root, `./.venv/Scripts/python.exe -m pip show semgrep` confirmed the package and its location. The first `--version` check failed in the restricted shell because Semgrep could not open the Windows certificate store. The version check succeeded outside that shell with `PYTHONUTF8=1` and `SEMGREP_ENABLE_VERSION_CHECK=0` set for the command session, and returned `1.190.0`. No certificate settings were changed. The README records manual installation and verification. The first scan is Step 4.3.

## Step 4.3 — Run Semgrep Against Controlled Sample Code

The first local scan used a temporary sample and one YAML rule. Semgrep parsed the Python source and matched the structure of a `logging.info` call with an argument named `api_key`. In a Semgrep pattern, `...` can match zero or more arguments. The YAML `pattern` value is interpreted by Semgrep. The sample function was never called and contained no credential value. The rule is intentionally narrow. It looks for this specific logging call and argument name and cannot track a credential through different variable names. [Semgrep rule syntax](https://docs.semgrep.dev/writing-rules/rule-syntax)

### Reproduce the scan

Create a temporary folder named `ReviewPilot-semgrep-example` under `$env:TEMP` and save these two files in it. Use `logging_sample.py` for the Python sample.

```python
import logging

def report_connection(api_key: str) -> None:
    logging.info("API key: %s", api_key)
    logging.info("Connection established")
```

Save the local rule as `logging-rule.yml`.

```yaml
rules:
  - id: avoid-api-key-logging
    languages: [python]
    severity: WARNING
    message: Report the connection status without logging the API key.
    pattern: logging.info(..., api_key)
```

From the ReviewPilot repository root in PowerShell, resolve the installed scanner path, then use `Push-Location` to switch to the sample folder. `--config` selects the local rule, `--metrics=off` disables telemetry, `--disable-version-check` skips the update check, and `--json` requests machine-readable findings. `Pop-Location` returns to the repository root. [Semgrep Community Edition scan options](https://docs.semgrep.dev/customize-semgrep-ce)

```powershell
$semgrep = (Resolve-Path .\.venv\Scripts\semgrep.exe).Path
$env:PYTHONUTF8 = "1"
Push-Location (Join-Path $env:TEMP "ReviewPilot-semgrep-example")
& $semgrep scan --config logging-rule.yml --metrics=off --disable-version-check --json --quiet logging_sample.py
Pop-Location
```

Semgrep 1.190.0 reported one `WARNING` with `check_id` of `avoid-api-key-logging`, `path` of `logging_sample.py`, and `start.line` of `4`. The status-only call on line 5 was unflagged. The scan returned exit code `0` and an empty `errors` list. By default, a successful scan can return exit code `0` with findings, so read the `results` list to determine whether any rules matched. Those JSON fields will inform the integration in Step 4.4. No new dependencies or application changes were needed.

## Step 4.4 — Integrate Semgrep Scan Results

`backend/semgrep_results.py` reads the Semgrep JSON report and returns a list of `SemgrepFinding` objects. Pydantic's `validation_alias` lets a field read from a differently named JSON key, similar to Jackson's `@JsonProperty` when reading a DTO. `AliasPath("start", "line")` reads `report_finding["start"]["line"]` into the model's `line` field. That line points to the source file scanned by Semgrep. The model also keeps the rule ID, filename, severity and message. It ignores other fields, including source excerpts.

`model_validate_json()` parses and validates the report in one call. A completed scan with empty `results` and `errors` lists returns `[]`. Invalid JSON, invalid finding fields, or a report containing scanner errors raise a generic `ValueError`. An incomplete scan can include findings, so callers must treat it as a failure even when some rules matched. This parser keeps Semgrep's own severity and location for the later combined report. No new dependencies were required.

### Verification

To reproduce the manual check, rerun the Step 4.3 scan with `--output report.json` added before `logging_sample.py`. That flag saves the JSON to the sample folder. From `backend` in PowerShell, start Python using `./.venv/Scripts/python.exe`. When the `>>>` prompt appears, enter:

```python
import os
from pathlib import Path
from semgrep_results import parse_semgrep_results

report = Path(os.environ["TEMP"]) / "ReviewPilot-semgrep-example" / "report.json"
findings = parse_semgrep_results(report.read_bytes())
print(findings[0].model_dump())
```

`Path` joins the folder and file names, similar to Java's `Path.resolve()`. `read_bytes()` reads the report as raw bytes and `model_dump()` turns the first finding into a Python dictionary. The live local scan yielded one `WARNING` from `avoid-api-key-logging` at line `4` of `logging_sample.py`.

From `backend` in PowerShell run `./.venv/Scripts/python.exe -m pytest -q tests/test_semgrep_results.py` to run the eight parser cases. `-m pytest` runs the installed Pytest module, and `-q` shows a short summary. The cases cover the expected finding shape, a clean scan, malformed JSON, missing scanner status, invalid source line types and scanner errors with partial findings. The complete backend suite was run with `./.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider` and reported `111 passed`. `-B` skips bytecode cache writes and `-p no:cacheprovider` disables Pytest's cache plugin for this run.

## Step 4.5 — Install and Understand Gitleaks

Gitleaks is a standalone secret scanner. Its rules look for likely credentials using patterns such as known token formats, and some rules check how random the matched value looks. A match indicates a likely exposure and gives a location to inspect. ReviewPilot will use secret scanning to identify sensitive content before sending authorized patches to Gemini. The Windows executable runs independently of the Python virtual environments. [Gitleaks documentation](https://github.com/gitleaks/gitleaks)

The user manually installed `Gitleaks.Gitleaks` version `8.30.1` via Winget. Winget reported that it added the `gitleaks` alias and updated `PATH`. The existing restricted shell could locate the installed binary but denied execution from the Winget package directory. Running the installed executable's `version` command outside that shell returned `8.30.1`. The README records the installation and how to verify it in a fresh PowerShell terminal. No application files or Python dependencies changed. The first scan is Step 4.6.

## Step 4.6 — Scan for Dummy Hardcoded Credentials

Gitleaks 8.30.1 scanned a temporary folder containing a fake API key assignment and an ordinary timeout setting. Its built-in `generic-api-key` rule flagged `samples/sample_config.py` at line 2. This scan used file contents without needing a Git repository. The folder scan returned one finding and exit code `1`. The scan of only the clean folder returned an empty JSON array and exit code `0`. We checked both reports and captured output to confirm that neither contained the synthetic value. The `Secret` field in the finding was `REDACTED`. [Gitleaks CLI reference](https://github.com/gitleaks/gitleaks/tree/v8.30.1#usage)

### Reproduce the scan

From the ReviewPilot root in a fresh PowerShell terminal where `gitleaks version` works, create a uniquely named folder under `$env:TEMP`. `New-Item` creates the folders and `Set-Content` writes the two sample files. The dummy value was created for this exercise and has no connection to an account or service.

```powershell
$fixture = Join-Path $env:TEMP ("ReviewPilot-gitleaks-" + [guid]::NewGuid())
$samples = Join-Path $fixture "samples"
$clean = Join-Path $samples "clean"
New-Item -ItemType Directory -Path $clean -Force | Out-Null
$dummyValue = "R7m3Z6q8L4w9P2k5V1f0N6s8U3d7H9x4"
@("# Synthetic scanner fixture", ('API_KEY = "{0}"' -f $dummyValue)) |
    Set-Content -LiteralPath (Join-Path $samples "sample_config.py") -Encoding ascii
"REQUEST_TIMEOUT_SECONDS = 10" |
    Set-Content -LiteralPath (Join-Path $clean "clean_config.py") -Encoding ascii
```

Run the two scans. `dir` scans files in the specified folder. `--redact=100` masks matched values in the output, and `--report-format json` with `--report-path` saves each report separately. `$LASTEXITCODE` shows the result of the most recent CLI invocation. `Pop-Location` returns to the repository root.

```powershell
Push-Location $fixture
gitleaks dir samples --redact=100 --no-banner --report-format json --report-path findings.json
$LASTEXITCODE
gitleaks dir samples/clean --redact=100 --no-banner --report-format json --report-path clean-findings.json
$LASTEXITCODE
Pop-Location
```

Expect `1` for the first exit code and `0` for the second. The first report should contain a single `generic-api-key` finding and the second report should contain `[]`. This demonstrates output masking. The source file itself still contains the original fixture value. Step 4.7 will address removing sensitive values from the content ReviewPilot prepares. No application code or dependencies changed in this step.

## Step 4.7 — Redact Detected Sensitive Information

`backend/secret_redaction.py` uses the `File`, `StartLine`, and `EndLine` fields from Gitleaks to replace flagged patch lines with `[REDACTED]`. Pydantic's `TypeAdapter` validates a top-level list of findings. In Java, this is similar to reading a JSON array with a Jackson `TypeReference<List<Location>>` and validating each object. The helper only needs the locations, so it can use a report where the scanner already masked the credential value. It expects a report from scanning the exact patch text as a single file. [Gitleaks finding format](https://github.com/gitleaks/gitleaks/blob/v8.30.1/report/finding.go)

Gitleaks reports one-based line numbers and an inclusive end line. `range(start_line - 1, end_line)` converts these into the correct zero-based Python list indexes because `range()` excludes its stop value. Each flagged line retains its unified diff prefix and line ending, so the existing mapper can still translate added patch lines into source file lines. The helper raises a generic `ValueError` for invalid JSON, another file's coordinates, an invalid range, or a match that overlaps a diff header or marker. It returns no patch in those cases. Step 4.8 will connect scanning and redaction to the AI workflow. No new dependencies were needed.

### Verification

The live test used a temporary `samples/sample.patch` with a hunk header on line 1, an ordinary timeout setting on line 2, and the synthetic API key assignment from Step 4.6 on an added line 3. From the temporary folder, `gitleaks dir samples --redact=100 --no-banner --report-format json --report-path findings.json` created a masked JSON report and exited with code `1` for the finding. For a manual check, start the backend Python interpreter from `backend` and pass the original patch text and report to `redact_gitleaks_findings(patch, report_json, file="samples/sample.patch")`. Use the same path reported in the JSON `File` field. The result contained `+[REDACTED]` on line 3, the timeout setting stayed intact, and `map_added_lines()` still returned `{3: 9}`. The original fixture and report were temporary.

From `backend` in PowerShell, run `./.venv/Scripts/python.exe -m pytest -q tests/test_secret_redaction.py`. `-m pytest` runs Pytest and `-q` shows the short result. Expect ten passing cases covering a clean report, CRLF and diff line mapping, overlapping multiline matches, malformed input and invalid locations. The full suite reported `121 passed`.

## Step 4.8 — Ensure Secret Scanning Precedes External AI Analysis

`review_code()` is the shared entry point for manual snippets and PR reviews. It now awaits `scan_and_redact_code()` before it creates a Gemini client. PR review passes `is_patch=True` so the redactor can preserve the diff prefixes and existing line mapping. A snippet uses ordinary line replacement. The earlier repository allowlist and patch sanitization remain in place for manual and automatic PR reviews.

`backend/gitleaks_scan.py` locates Gitleaks on `PATH`. Python's `subprocess.run()` invokes the installed executable with an argument list, similar to Java's `ProcessBuilder`. The code is sent as UTF-8 through standard input. Gitleaks runs in an empty temporary directory with a minimal environment and writes a masked JSON report there. The source code is never written to a temporary file. `TemporaryDirectory` cleans up when the `with` block exits, similar to scoped resource cleanup with Java's try-with-resources. `asyncio.to_thread()` moves the synchronous process call off FastAPI's async event loop so other requests can continue while the scanner runs.

The runner requires a valid report and a matching exit status: `0` for a clean scan and the configured `10` for findings. It limits the scan to 10 seconds. Malformed reports, mismatched statuses, unavailable executables and unusable finding locations all stop the affected request before Gemini. The scanner examines the code body. Patches are already filtered by filename before reaching the AI service, and authorization still controls which repositories are sent for review. Gitleaks is required on `PATH` for AI review and remains a standalone executable. No Python dependencies were added. [Gitleaks stdin usage](https://github.com/gitleaks/gitleaks/tree/v8.30.1#stdin)

### Verification

From `backend` in PowerShell, run `./.venv/Scripts/python.exe -m pytest -q tests/test_gitleaks_scan.py tests/test_ai_review.py` to exercise the scanner and AI boundary. The focused cases mock the child process and Gemini client. They check UTF-8 input, clean scans, redaction, malformed or missing reports, exit-code mismatches, unavailable executables, timeouts and the order of the scanner and Gemini calls. The full backend suite reported `134 passed`.

The live local check used Gitleaks 8.30.1 on a synthetic credential in a snippet and a unified diff, plus a clean snippet. The Gemini client was mocked and captured the exact request JSON. It received the redacted versions of both detections and the original clean snippet. The diff still mapped patch line 3 to source line 9. A separate check removed Gitleaks from the verification process's `PATH` and confirmed that Gemini was never initialized. No external requests were made.

## Step 4.9 — Implement a Common Finding Model

`backend/review_models.py` now defines `CommonFinding` as an internal Pydantic model, similar to a shared Java DTO. It holds the producing tool, filename, one-based line number, line type, category, and message. `FindingSource` and `FindingLineType` are enums. They restrict input to the tools ReviewPilot uses and to `source` or `patch` line numbering. For example, line 4 from Semgrep can mean line 4 in the file, while line 4 from Gemini can mean the fourth line of the diff.

`FindingSeverity | None = None` allows a severity from the existing enum or an absent value. Rule ID and suggestion are also optional because the tools supply different details. `ConfigDict(extra="forbid")` rejects any undeclared field, including a raw scanner `secret` field. The callers that convert tool results must supply a safe message. The existing `ReviewFinding` and `ReviewResult` still define the JSON schema sent to Gemini. Conversion and combining are Step 4.10. This step added no dependencies.

### Verification

For a manual check, start `./.venv/Scripts/python.exe` from `backend` in PowerShell and enter the following at the `>>>` prompt. The object represents a Gitleaks match whose coordinates refer to a scanned patch. Expect `patch None` from `print()`.

```python
from review_models import CommonFinding

finding = CommonFinding(
    source="gitleaks",
    file="config.py",
    line=2,
    line_type="patch",
    category="security",
    message="Possible credential in the patch",
    rule_id="generic-api-key",
)
print(finding.line_type.value, finding.severity)
```

From `backend` in PowerShell, run `./.venv/Scripts/python.exe -m pytest -q tests/test_review_models.py`. `-m pytest` runs Pytest and `-q` shows the short result. The new cases accept examples from all three tools, reject invalid line numbers, enum values and undeclared fields, and check the Gemini response schema. A separate verification compared the complete generated Gemini schema with the one from the committed backend model and confirmed they were equal. The full backend suite reported `145 passed`.

## Step 4.10 — Combine Security and AI Review Results

`backend/combined_review.py` defines `combine_pr_findings()`. It takes the findings for one PR snapshot and converts each tool's result into `CommonFinding`. This is similar to a Spring service mapping several DTO types into one reporting DTO. Python's `Iterable` means the function accepts any collection it can loop over. `for file, finding in gemini_findings` unpacks a pair into the original GitHub path and the model's finding, matching the pairs returned by `review_patch_findings()` in `backend/pr_review.py`.

- Gemini entries use the original path from the PR review and retain the patch line, category, severity and suggestion.
- Semgrep entries use the parsed source file path and source line. ReviewPilot categorizes this input as security analysis. The combiner maps Semgrep's current severities into `FindingSeverity` and maps legacy `INFO`, `WARNING`, and `ERROR` to low, medium, and high. An unfamiliar severity is left unset. [Semgrep severity reference](https://docs.semgrep.dev/writing-rules/rule-syntax#required)
- Gitleaks entries use the original PR path supplied alongside the finding and the starting line from scanning that file's patch. The location parser now retains the optional `RuleID`. The common finding uses a fixed description and includes no `Secret`, `Match`, or scanner-supplied description. Gitleaks severity is left unset.

The function returns one list in Gemini, Semgrep, then Gitleaks order. It preserves input order within each tool's results. It does not infer which source line corresponds to a patch line. Deduplication is Step 4.11, and wiring the results into published GitHub reports is Step 4.12. No new dependencies were added.

### Verification

From `backend` in PowerShell, start `./.venv/Scripts/python.exe` and enter the following in the `>>>` prompt. The scanner inputs are synthetic JSON strings in their real report formats. The sample does not call Gemini or run a scanner.

```python
from combined_review import combine_pr_findings
from review_models import ReviewFinding
from secret_redaction import parse_gitleaks_locations
from semgrep_results import parse_semgrep_results

ai = ReviewFinding(
    file="settings.py", line=4, category="bug", severity="low",
    message="Handle missing settings", suggestion="Use a default",
)
static = parse_semgrep_results(
    '{"results":[{"check_id":"avoid-api-key-logging","path":"settings.py",'
    '"start":{"line":4},"extra":{"severity":"WARNING","message":"Avoid logging API keys"}}],'
    '"errors":[]}'
)
secrets = parse_gitleaks_locations(
    '[{"File":"","StartLine":4,"EndLine":4,"RuleID":"generic-api-key","Secret":"REDACTED"}]'
)
combined = combine_pr_findings(
    [("settings.py", ai)], static, [("settings.py", finding) for finding in secrets]
)
print([(finding.source.value, finding.line_type.value, finding.line) for finding in combined])
```

Expect `[('gemini', 'patch', 4), ('semgrep', 'source', 4), ('gitleaks', 'patch', 4)]`. From the same `backend` directory, run `./.venv/Scripts/python.exe -m pytest -q tests/test_combined_review.py` to see a short summary of the ten combiner cases. They cover mixed inputs, empty results, secret omission, and severity mapping. The full backend suite reported `155 passed`.

## Step 4.11 — Implement Basic Finding Deduplication

After normalizing tool output into `CommonFinding` objects, `combine_pr_findings()` passes its list through `deduplicate_findings()` in `backend/combined_review.py`. The helper builds a tuple from each finding's tool, file, line type, line number, category, severity, rule ID, message, and suggestion. A tuple is an ordered collection of fixed values. Here it acts like a Java record used as a lookup key. A Python `set`, similar to a Java `HashSet`, tracks keys that have already appeared. The output list preserves the first occurrence of each key in the order it arrived.

Two findings with the same line number can refer to different coordinates or reflect different tools and rules. Including those fields in the key preserves both findings. This step checks exact equality of the normalized fields and leaves comparisons across tools or between differently worded findings for future work. The combiner's output will feed the consolidated GitHub report in Step 4.12. No new dependencies were added.

### Verification

For a manual check, create `finding` using the Step 4.9 example from `backend` in PowerShell. In the same Python session, enter the following. `model_copy()` creates a separate object with the same field values. Expect `1`.

```python
from combined_review import deduplicate_findings

print(len(deduplicate_findings([finding, finding.model_copy()])))
```

From `backend` in PowerShell, run `./.venv/Scripts/python.exe -m pytest -q tests/test_combined_review.py`. `-m pytest` runs Pytest and `-q` shows a short summary. Expect 19 cases, including nine new cases covering duplicate removal, first-occurrence ordering, separate reports at the same line number, and the combiner's use of deduplication. The full backend suite reported `164 passed`.

## Step 4.12 — Publish Consolidated PR Reports

An authorized GitHub webhook still acknowledges the event before the background work starts. `review_and_publish_summary()` checks the event commit, fetches the changed-file list, and checks the head again. It uses `asyncio.gather()` to run the two local security checks concurrently. This is similar to waiting for two independent futures in Java. `PrPatchScan` is a Python `@dataclass`, which generates a constructor for the findings, redacted patches, and status fields.

- `pr_security.py` runs Gitleaks on the original available text patches. The scanner returns locations and rule IDs. ReviewPilot uses them to redact patches before the existing filters and Gemini input check. The publisher receives only the safe details needed to describe a detection. If a patch cannot be scanned or safely redacted, it is withheld from Gemini.
- `github_client.py` streams Python file content from GitHub by the blob SHA in the verified changed-file response. This keeps Semgrep's source line tied to the exact file version. `semgrep_scan.py` stages that content in a temporary directory under generated names, runs the local rule in `semgrep_rules.yml`, and restores the repository filename in each finding. The subprocess gets temporary settings and runtime paths. Metrics and version checks are disabled, and the scan does not execute the Python source. [GitHub Git blob API](https://docs.github.com/en/rest/git/blobs#get-a-blob) · [Semgrep scan options](https://docs.semgrep.dev/cli-reference#semgrep-scan)
- After Gemini finishes or fails, `combine_pr_findings()` normalizes and deduplicates the available results. The Markdown report includes the commit, each tool's status, totals and findings with their line types. `format_report_text()` redacts supported patterns and escapes untrusted text before publishing. The task rechecks the PR head before creating one summary comment and before any eligible Gemini inline comments.

The report distinguishes completed, partial, failed and skipped checks. Each security check handles at most 20 files within a 30-second budget. Semgrep uses one local rule, only handles changed Python files up to 256 KiB, and can match pre-existing code in those files. The summary shows up to 30 findings while preserving the overall counts. No Python packages were added. Gitleaks uses `PATH`, and an alternative Semgrep executable can be set with `SEMGREP_EXECUTABLE` as shown in `.env.example`.

### Verification

From `backend` in PowerShell, run `./.venv/Scripts/python.exe -m pytest -q tests/test_webhooks.py tests/test_pr_review.py tests/test_semgrep_results.py`. `-m pytest` runs Pytest and `-q` shows a short result. The integration cases use simulated GitHub and Gemini responses. They check a three-tool report, independent tool failures, redaction before Gemini, exact file retrieval, missing Semgrep coverage and stale commit handling. The full backend suite reported `169 passed`.

A local integration check ran both installed scanners on synthetic code while mocking GitHub and Gemini. The first attempt revealed that Semgrep's restricted subprocess environment needed writable temporary paths and tool settings. After configuring those paths inside the scan's temporary directory, the check captured three findings in one report and a Gemini inline comment at source line 4. It verified that neither the summary nor the Gemini request included the dummy value. A separate live Semgrep run verified coverage of both a matching and a clean file. To check the workflow from GitHub, follow the automatic report steps in `README.md` with the authorized demo PR and inspect the new comment for the commit SHA, three tool statuses, and findings. No live GitHub comment was posted during verification.

## Step 4.13 — Test Security Scanning Functionality

`backend/tests/test_pr_security.py` exercises PR-level security scanning. One case simulates a failed Gitleaks scan followed by a successful one. ReviewPilot withholds the failed patch, prepares the successful patch with its flagged line redacted, and includes its finding under a partial Gitleaks status. The other case verifies that a finding on a diff header can appear in the report while the patch is withheld from Gemini because the location cannot be safely redacted.

`backend/tests/test_semgrep_scan.py` simulates the Semgrep subprocess. The test checks that ReviewPilot stages exactly the expected bytes under a generated filename and maps the finding back to the PR path and source line. A negative case rejects a reported filename outside the staged set. This fixture checks both arguments and results, similar to using a Mockito answer to inspect an invocation. The tests use synthetic inputs and require no scanner binaries, credentials, or external network access. No production code or dependencies changed.

### Verification

From `backend` in PowerShell, run `./.venv/Scripts/python.exe -m pytest -q tests/test_pr_security.py tests/test_semgrep_scan.py`. `-m pytest` runs Pytest, and `-q` shows the short summary. Expect four passing regression cases. The full suite ran using `./.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider` and reported `173 passed`.

The local end-to-end check sent a signed FastAPI webhook through `TestClient`, used the real Gitleaks and Semgrep executables on synthetic code, and mocked GitHub and Gemini. The initial run recorded a Semgrep failure. A diagnostic standalone scan completed in 10.8 seconds, and the signed-webhook retry completed with Semgrep taking 11.3 seconds. The exact cause of the initial failure was not established. The successful run produced one consolidated report with all three tools, one correctly located inline comment, and no dummy credential in the report or Gemini request. A stale event produced no further publication.

## Step 4.14 — Day 4 Documentation and Knowledge Review

### Current application flow

1. FastAPI receives a signed GitHub pull request webhook, validates the request, checks repository authorization, and schedules a background review for the event commit.
2. The background task verifies the PR head before and after retrieving changed files. Gitleaks scans available patches locally, and Semgrep applies the bundled logging rule to changed Python source fetched by blob SHA.
3. ReviewPilot retains only safe Gitleaks finding details for the report. It redacts flagged patch lines and withholds patches it cannot safely prepare. The shared `review_code()` entry point scans the prepared code again before sending it to Gemini. Pydantic validates Gemini's response.
4. The combiner converts Gemini, Semgrep, and Gitleaks results into `CommonFinding` records, keeps the tool and line type for each, and removes exact duplicates. The report lists each tool's completion status alongside its available findings.
5. ReviewPilot rechecks the commit and publishes the consolidated summary. It also maps eligible Gemini patch lines to added source lines and checks the head before each inline comment.

### Verification and troubleshooting

The backend suite reported 173 passing tests, including the security and stale-commit cases. During live setup, the forwarded health endpoint returned HTTP 200, while the forwarded webhook probe returned HTTP 503 with `Webhook secret is not configured`. The root `.env` contained a configured secret. Loading it with Uvicorn's `--env-file ../.env` made a signed local ping return HTTP 200. The user subsequently confirmed that the live workflow worked after pushing a commit to the demo PR. [Startup and verification instructions](../README.md#automatic-consolidated-pr-report)

Gitleaks and Semgrep are standalone executables. The Day 4 integration scans available patches and changed Python files with the documented limits. The user chose to close Day 4 and deferred the knowledge review and independent exercise. Day 5 will add functional API and UI tests for the demo application, building on the current backend test suite and PR workflow.

## Day 4 Optional Task — Integrate OSV-Scanner

OSV-Scanner checks pinned package names and versions against known vulnerability advisories. This is similar to running a dependency audit on Maven artifacts. The user installed the standalone Windows executable with Winget from the repository root using `winget install --id Google.OSVScanner --exact --source winget`. `osv-scanner --version` reported `2.8.1`. No Python packages were added. [OSV-Scanner installation](https://google.github.io/osv-scanner/installation/#windows-winget)

`scripts/check-dependencies.ps1` runs from the repository root it derives from `$PSScriptRoot`. PowerShell's `@scanArguments` passes the entries of an array as separate command arguments, similar to passing a list to Java's `ProcessBuilder`. Each `--lockfile` selects one specific requirements file. The `requirements.txt:` prefix tells OSV-Scanner to parse the development manifest as pip requirements, and that file includes the runtime requirements with `-r`. `--no-resolve` keeps the scan focused on the declared packages. It does not audit every dependency installed in the virtual environment. The command contacts OSV for advisories and runs independently of the webhook. [OSV-Scanner source options](https://google.github.io/osv-scanner/usage/scan-source#specify-lockfiles)

### Verification

From the ReviewPilot repository root in PowerShell, run `./scripts/check-dependencies.ps1` and then `$LASTEXITCODE`. The real scan found six packages in the runtime manifest and eight in the development manifest, which includes the six runtime packages. OSV-Scanner reported `No issues found` and exited with `0` at the time of the scan. The wrapper returned the unchanged codes `0`, `1`, `127`, and `128` in a separate check with a temporary stand-in. `1` reports findings, `127` reports a general error, and `128` reports that no packages were found. The restricted shell blocked local PowerShell scripts, so both checks ran in the normal shell without changing system settings. [OSV-Scanner return codes](https://google.github.io/osv-scanner/output/#return-codes)

## Day 4 Optional Task — Integrate Ruff

Ruff checks Python source for common mistakes such as unused imports and undefined names. It plays a similar role to Checkstyle or PMD in a Java project. The user installed `ruff==0.17.8` into `backend/.venv` using pip, and the tool is pinned in `backend/requirements-dev.txt` as a development dependency.

The first lint run with the version's defaults reported 22 findings about import ordering, an unnecessary explicit UTF-8 argument, and broad exception handling. The project now uses `backend/ruff.toml` to specify an initial baseline of Pyflakes (`F`) and selected pycodestyle rule groups (`E4`, `E7`, `E9`) with Python 3.13 as the target. This gives developers a consistent starting check for correctness and avoids changing existing import conventions or background error handling as part of setup. [Ruff rules](https://docs.astral.sh/ruff/rules/)

### Verification

From the ReviewPilot repository root in PowerShell, run `./backend/.venv/Scripts/ruff.exe check --no-cache backend`. `check` examines files for lint violations and `--no-cache` skips cache writes. The backend returned `All checks passed!`. A negative check piped `import os` to Ruff using `--stdin-filename backend/ruff_sample.py -`. That flag gives the synthetic code a filename for settings lookup, and `-` reads from standard input. Ruff returned `F401` for the unused import and exit code `1`. The full backend suite reported `173 passed`, `pip check` reported no broken requirements, and OSV-Scanner returned `No issues found` after scanning the updated development manifest with nine pinned packages.

# Day 5 — Playwright and Pytest

Status: Partially verified. The user chose to start Day 6 with remaining Day 5 tasks open.

The task app lives in the separate `ReviewPilot-Demo-App` repository. Its React UI calls FastAPI endpoints for demo login, task creation, completion, and filtering. The React production build passed. A browser check in installed Chrome verified the login and task flow.

The demo repository now has five Pytest and HTTPX API tests and one Playwright browser smoke test. The API tests passed against a live local FastAPI server and generated JUnit XML. The browser test covers task creation, completion, and the Open and Completed filters. Playwright installation, execution, and failure artifacts remain pending. The demo README has the startup commands and the planned artifact paths that Day 6 will use.

# Day 6 — GitHub Actions and Quality Gates

Status: In progress at Step 6.5.

## Step 6.1 — Understand CI/CD and GitHub Actions

Continuous integration (CI) automatically builds and tests proposed changes. GitHub Actions can start a CI workflow when a pull request changes. Continuous delivery (CD) takes changes that pass those checks and prepares them for release. Day 6 uses CI to test pull requests and report their quality checks. [GitHub’s CI guide](https://docs.github.com/en/actions/get-started/continuous-integration)

The first workflow will run the existing ReviewPilot backend tests. A later workflow in `ReviewPilot-Demo-App` will start the demo API and UI and run their smoke tests. ReviewPilot will then retrieve the result for the matching commit and report it on the PR. The user correctly identified GitHub Actions as the test executor and ReviewPilot as the reporting service. This walkthrough needed no setup commands or dependencies.

## Step 6.2 — Understand Workflows, Jobs, Steps and Runners

A GitHub Actions workflow defines when automation starts and which jobs run. Our example used one backend test job with steps to check out the source, set up Python, install the development requirements, and run Pytest. The runner is the machine that executes the job. The steps of one job share that runner, so the Pytest step can use the packages installed in an earlier step. The user correctly identified the Pytest command as a step. This walkthrough required no workflow files or packages. [GitHub Actions concepts](https://docs.github.com/en/actions/get-started/understand-github-actions)

## Step 6.3 — Create the First GitHub Actions Workflow

`.github/workflows/backend-ci.yml` defines **Backend CI** in the ReviewPilot repository. `on` lists events that can start it. The `push` filter matches the branch receiving the push, and the `pull_request` filter matches the PR's target branch. Both filters include `main` and `master` because the user pushes to the primary branch and the current local branch tracks `origin/master`. [GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#on)

The `backend-tests` job uses a GitHub-hosted Ubuntu runner and read-only repository contents permission. `uses` runs a reusable GitHub Action. The checkout and Python setup actions are pinned to release commit SHAs, and checkout leaves no saved Git credentials for the test steps. `run` executes a command on the runner. The job installs the existing development requirements from the root and then runs Pytest with `working-directory: backend`, where the test imports resolve. No new local dependencies or repository secrets were needed. [Checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) · [Setup Python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0)

The workflow parsed successfully in a local YAML check, and `python -m pytest -q` from `backend` reported `173 passed`. The user confirmed the hosted workflow with a screenshot of **Backend CI** run #1. The push of commit `e8fa914` to `master` triggered the run, and GitHub reported **Success** for the `backend-tests` job. The screenshot shows a 27-second run. Open **backend-tests → Run backend tests** in GitHub to see Pytest's detailed output.

## Step 6.4 — Configure the Demo Repository's PR Workflow

`ReviewPilot-Demo-App/.github/workflows/demo-pr-ci.yml` defines **Demo PR CI**. The `pull_request` trigger watches PRs targeting `main` for `opened`, `synchronize`, and `reopened` events. Pushing another commit to the demo PR branch produces a `synchronize` event. The `pr-event` job uses a GitHub-hosted Ubuntu runner and prints the PR number and head SHA from GitHub's event data. These values enter the shell through environment variables. The metadata-only job needs no repository token permissions or new dependencies. Step 6.5 will add checkout of the head commit identified by this SHA. [GitHub workflow event types](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#pull_request)

Local verification parsed the YAML, checked the event configuration, and ran the shell script with sample PR metadata. It printed the expected PR number and SHA and failed when the SHA was missing. In the hosted verification, the user shared the **Demo PR CI → pr-event → Verify PR event** log. GitHub showed a successful job and printed **Demo PR #1** with head commit `f5249db`. The job verified event metadata. Step 6.5 will use the full SHA to check out the precise revision on the runner.

## Step 6.5 — Checkout the Correct PR Code

The demo workflow now passes `github.event.pull_request.head.sha` as the `ref` input to `actions/checkout`. The action places the files from that exact Git commit onto the runner. A branch can advance while a run is queued, while its original commit SHA stays fixed. ReviewPilot already uses the webhook's PR head SHA for code review, so later it can match the workflow result to the same revision. Checkout uses read-only repository contents permission and leaves no saved Git credentials in the working copy. [GitHub checkout by PR head SHA](https://github.com/actions/checkout#checkout-pull-request-head-commit-instead-of-merge-commit)

`git rev-parse HEAD` prints the full SHA of the checked-out commit. Bash's `$(...)` captures that output into `checked_out_sha`, and `test "$checked_out_sha" = "$PR_HEAD_SHA"` exits successfully when the strings match. A mismatch fails the step before later test steps can run. No new local dependencies were added. Local YAML validation confirmed the checkout settings. The Bash verification passed using the current demo commit and failed with a deliberately different SHA.

After pushing this change to the demo PR branch, open **Actions → Demo PR CI → pr-event → Verify checked-out commit** in the demo repository. Expect both 40-character SHAs to match and the step to show success. Hosted verification is pending.

# Day 7 — Persistence and Dashboard

Status: Not started.

---

# Learning Entry Template

Use this template after each completed step.

## Step Number and Title

### What We Implemented

Describe the implemented functionality.

### Why We Needed It

Explain the problem this component solves.

### Concepts Learned

Explain the new technical concepts introduced.

### Dependencies Introduced

For each dependency, record:

- Name.
- Purpose.
- Installation command.
- Where it is used.
- How installation was verified.

### Commands Executed

Record commands, their purpose and required working directory.

### Files Created or Modified

Explain the responsibility of each important file.

### How It Works

Explain the implementation and internal data flow.

### Connection With Existing Components

Explain how this functionality interacts with the rest of the project.

### Java and Spring Boot Comparison

Where applicable, compare Python concepts with familiar Java concepts.

### Errors Encountered

Record errors, root causes and resolutions.

### Verification

Document how the functionality was tested and the actual results.

### Important Interview Questions

Record relevant technical questions and their answers.

### Known Limitations

Document current limitations and possible improvements.

---

# Dependency Reference

Maintain a consolidated reference of all dependencies introduced throughout the project.

# Architecture Decisions

Record important decisions and their reasoning.

# Troubleshooting Reference

Record common errors and their solutions.

# Useful Commands

Maintain a reference of frequently used development and testing commands.
