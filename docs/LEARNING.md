# ReviewPilot — Learning Notes

## Purpose

This document records the technical concepts, commands, dependencies, architectural decisions and troubleshooting experience gained while developing ReviewPilot.

Update this document after every verified development milestone.

Keep explanations practical and beginner-friendly.

---

# Day 1 — Python and FastAPI

Status: In progress.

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

# Day 2 — GitHub Integration and Webhooks

Status: Not started.

# Day 3 — AI-Powered Code Review

Status: Not started.

# Day 4 — Security and Static Analysis

Status: Not started.

# Day 5 — Playwright and Pytest

Status: Not started.

# Day 6 — GitHub Actions and Quality Gates

Status: Not started.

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
