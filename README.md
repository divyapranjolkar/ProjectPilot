# ProjectPilot

**One toolbox. Every Python project.**

ProjectPilot is a Python developer toolkit for inspecting Python projects, identifying their environments and dependencies, discovering application entry points, detecting testing frameworks, preparing test execution, and generating project reports.

It provides a command-line interface (CLI) for understanding a Python project's structure and development setup.

## Features

### 1. Project Inspection
- Discover Python files.
- Identify dependency files.
- Detect virtual environments.
- Inspect project directories.
- Exclude common generated and environment directories from inspection.

### 2. Environment Inspection
- Detect the Python runtime.
- Identify project virtual environments.
- Locate Python executables and site-packages.
- Identify the active project environment where possible.

### 3. Dependency Inspection
- Discover dependency files.
- Read dependencies from `requirements.txt` and `pyproject.toml`.
- Evaluate PEP 508 environment markers.
- Compare declared dependencies against installed packages.
- Identify missing dependencies.

### 4. Execution Discovery
- Discover recognized Python application entry points.
- Detect supported frameworks, including Streamlit, Flask, FastAPI, and Django.
- Generate suggested launch commands.
- Do not automatically execute discovered application files.

### 5. Test Management
- Discover test files.
- Detect supported testing frameworks, including `unittest` and `pytest`.
- Generate test execution commands.
- Prepare test execution plans.

### 6. Test Execution
- Require explicit approval before executing tests.
- Report execution results, failures, and timeouts.
- Do not execute tests during ordinary project inspection.

**Important:** Approved test execution is not sandboxed. Tests can access files, networks, and resources available to the current operating-system account.

### 7. Diagnostics
- Identify project configuration and development issues.
- Report errors, warnings, and informational findings.
- Provide recommendations based on detected conditions.

### 8. Project Reports
- Generate structured project reports.
- Export reports in JSON and Markdown formats.

## Installation

Clone the repository:

```bash
git clone https://github.com/divyapranjolkar/ProjectPilot.git
cd ProjectPilot
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Install ProjectPilot:

```bash
python -m pip install -e .
```

## Usage

ProjectPilot provides the following CLI commands.

| Command | Purpose |
|---|---|
| `projectpilot inspect .` | Inspect project structure |
| `projectpilot environment .` | Inspect Python environments |
| `projectpilot dependencies .` | Inspect project dependencies |
| `projectpilot discover .` | Discover application entry points |
| `projectpilot launch-command .` | Generate a suggested launch command |
| `projectpilot tests .` | Discover tests and testing frameworks |
| `projectpilot run-tests .` | Prepare test execution |
| `projectpilot diagnose .` | Run project diagnostics |
| `projectpilot report .` | Generate a project report |

### Example: Run diagnostics

```bash
projectpilot diagnose .
```

### Example: Discover tests

```bash
projectpilot tests .
```

### Example: Execute tests with approval

```bash
projectpilot run-tests . --approve
```

Test execution requires explicit approval.

### Example: Generate a JSON report

```bash
projectpilot report . --output reports/project_report.json --format json
```

## Running the Test Suite

Clone the repository, activate its virtual environment, and run:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m unittest discover -s tests -v
```

## Project Structure

```text
ProjectPilot/
│
├── src/
│   └── projectpilot/
│       ├── __init__.py
│       ├── cli.py
│       ├── inspector.py
│       ├── environment.py
│       ├── dependencies.py
│       ├── execution.py
│       ├── test_manager.py
│       ├── test_executor.py
│       ├── diagnostics.py
│       └── report_generator.py
│
├── tests/
│   ├── test_inspector.py
│   ├── test_environment.py
│   ├── test_dependencies.py
│   ├── test_execution.py
│   ├── test_framework_detection.py
│   ├── test_test_executor.py
│   ├── test_diagnostics.py
│   └── test_report_generator.py
│
├── reports/
├── examples/
├── pyproject.toml
├── README.md
└── LICENSE
```

## Design Principles

- **Inspection first:** Understand a project before taking action.
- **Explicit approval:** Test execution requires user approval.
- **No automatic application execution:** Discovering an entry point does not mean