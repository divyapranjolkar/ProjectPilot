\<div align="center">

# 🚀 ProjectPilot

### ONE TOOLBOX. EVERY PYTHON PROJECT.

**Your Python Project. One Control Center.**

Inspect 🔍   Analyze ⚙️   Diagnose 🩺   Report 📊

\<br>

\<a href="[https://github.com/divyapranjolkar/ProjectPilot](https://github.com/divyapranjolkar/ProjectPilot)">
&#x20; \<img src="[https://img.shields.io/badge/PROJECTPILOT-0.1.0-6366F1?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/PROJECTPILOT-0.1.0-6366F1?style=for-the-badge\&logo=python\&logoColor=white)" alt="ProjectPilot">
\</a>
\<img src="[https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python 3.10+">
\<img src="[https://img.shields.io/badge/License-MIT-16A34A?style=for-the-badge](https://img.shields.io/badge/License-MIT-16A34A?style=for-the-badge)" alt="MIT License">
\<img src="[https://img.shields.io/badge/Status-Alpha-EAB308?style=for-the-badge](https://img.shields.io/badge/Status-Alpha-EAB308?style=for-the-badge)" alt="Alpha">

\<br>\<br>

\<a href="#-features">Features\</a>  · 
\<a href="#-installation">Installation\</a>  · 
\<a href="#-usage">Usage\</a>  · 
\<a href="#-architecture">Architecture\</a>  · 
\<a href="#-contributing">Contributing\</a>

\<br>

[**⭐ Explore ProjectPilot**](https://github.com/divyapranjolkar/ProjectPilot)

\</div>

---

## 🌌 About ProjectPilot

Managing a Python project involves more than writing code. You need to understand its structure, dependencies, runtime environment, application entry points, testing framework, and configuration.

ProjectPilot brings these inspection workflows together in one command-line toolkit.

It helps developers understand what exists inside a Python project, identify potential issues, prepare execution commands, and generate structured reports.

\<table>
\<tr>
\<td align="center" width="25%">
\<h2>🔍\</h2>
\<b>INSPECT\</b>
\<br>\<sub>Explore project structure\</sub>
\</td>
\<td align="center" width="25%">
\<h2>⚙️\</h2>
\<b>ANALYZE\</b>
\<br>\<sub>Understand environments\</sub>
\</td>
\<td align="center" width="25%">
\<h2>🩺\</h2>
\<b>DIAGNOSE\</b>
\<br>\<sub>Identify potential issues\</sub>
\</td>
\<td align="center" width="25%">
\<h2>📊\</h2>
\<b>REPORT\</b>
\<br>\<sub>Generate project reports\</sub>
\</td>
\</tr>
\</table>

## ⚡ Features

\<table>
\<tr>
\<td width="50%" valign="top">

### 🔍 Project Inspector

Discover what's inside your Python project.

- Python source file discovery
- Dependency file identification
- Virtual environment detection
- Directory inspection
- Exclusion of common generated directories

\</td>
\<td width="50%" valign="top">

### ⚙️ Environment Inspector

Understand your Python environment.

- Python runtime detection
- Virtual environment discovery
- Python executable location
- Site-packages discovery
- Active environment identification where possible

\</td>
\</tr>
\<tr>
\<td width="50%" valign="top">

### 📦 Dependency Inspector

Understand package requirements.

- `requirements.txt` parsing
- `pyproject.toml` parsing
- PEP 508 environment marker evaluation
- Installed package comparison
- Missing dependency detection

\</td>
\<td width="50%" valign="top">

### 🧩 Execution Discovery

Discover possible application entry points.

- Streamlit detection
- Flask detection
- FastAPI detection
- Django detection
- Suggested launch command generation

\</td>
\</tr>
\<tr>
\<td width="50%" valign="top">

### 🧪 Test Manager

Understand your testing setup.

- Test file discovery
- `unittest` detection
- `pytest` detection
- Test command generation
- Execution plan preparation

\</td>
\<td width="50%" valign="top">

### 🛡️ Controlled Test Execution

Keep execution under your control.

- Explicit execution approval
- Test result reporting
- Failure reporting
- Timeout reporting
- No automatic test execution during ordinary inspection

\</td>
\</tr>
\<tr>
\<td width="50%" valign="top">

### 🩺 Diagnostics

Identify potential project issues.

- Configuration checks
- Error and warning reporting
- Informational findings
- Context-based recommendations

\</td>
\<td width="50%" valign="top">

### 📊 Report Generator

Convert inspection results into reports.

- Structured project reports
- JSON export
- Markdown export
- Diagnostic summaries

\</td>
\</tr>
\</table>

---

## 🔄 Architecture — How It Works

ProjectPilot follows an inspection-first workflow.

```mermaid
flowchart TD
    A(["🚀 Python Project"]) --> B["🔍 Project Inspection"]
    B --> C["⚙️ Environment Analysis"]
    B --> D["📦 Dependency Analysis"]
    B --> E["🧩 Entry Point Discovery"]
    B --> F["🧪 Test Discovery"]

    C --> G["🩺 Diagnostics"]
    D --> G
    E --> G
    F --> G

    G --> H["📊 Project Report"]

    F --> I{"🛡️ Explicit Approval?"}
    I -->|Approved| J["▶️ Test Execution"]
    I -->|Not Approved| K["⏸️ Execution Not Started"]
```

---

## 🏁 Installation

### 1. Clone the repository

```bash
git clone https://github.com/divyapranjolkar/ProjectPilot.git
cd ProjectPilot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 4. Install ProjectPilot

```bash
python -m pip install -e .
```

### 5. Verify installation

```bash
projectpilot --help
```

---

## 🎮 Usage — Your Command Center

Run ProjectPilot commands from the directory of the Python project you want to inspect.

| Command                         | Description                           |
| :------------------------------ | :------------------------------------ |
| `projectpilot inspect .`        | 🔍 Inspect project structure          |
| `projectpilot environment .`    | ⚙️ Inspect Python environments        |
| `projectpilot dependencies .`   | 📦 Inspect dependencies               |
| `projectpilot discover .`       | 🧩 Discover application entry points  |
| `projectpilot launch-command .` | 🚀 Generate suggested launch commands |
| `projectpilot tests .`          | 🧪 Discover tests and frameworks      |
| `projectpilot run-tests .`      | ▶️ Prepare test execution             |
| `projectpilot diagnose .`       | 🩺 Run project diagnostics            |
| `projectpilot report .`         | 📊 Generate project reports           |

### 💻 Command Examples

**🔍 Inspect a project**

```bash
projectpilot inspect .
```

**📦 Check dependencies**

```bash
projectpilot dependencies .
```

**🧪 Discover tests**

```bash
projectpilot tests .
```

**🩺 Run diagnostics**

```bash
projectpilot diagnose .
```

**▶️ Execute tests with explicit approval**

```bash
projectpilot run-tests . --approve
```

**📊 Generate a JSON report**

```bash
projectpilot report . --output reports/project_report.json --format json
```

---

## 🏗️ Project Structure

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
├── LICENSE
└── .gitignore
```

---

## 🧪 Run the Test Suite

Verify the ProjectPilot test suite from the repository root.

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m unittest discover -s tests -v
```

---

## 🔐 Safety First

ProjectPilot is designed around controlled inspection and explicit execution.

\<table>
\<tr>
\<td>🔍 \<b>Inspection First\</b>\</td>
\<td>Understand the project before taking action.\</td>
\</tr>
\<tr>
\<td>✋ \<b>Explicit Approval\</b>\</td>
\<td>Require approval before executing tests.\</td>
\</tr>
\<tr>
\<td>🚫 \<b>No Automatic App Execution\</b>\</td>
\<td>Discovering an entry point does not automatically run it.\</td>
\</tr>
\<tr>
\<td>📋 \<b>Transparent Findings\</b>\</td>
\<td>Report detected conditions and recommendations.\</td>
\</tr>
\<tr>
\<td>⚠️ \<b>Honest Diagnostics\</b>\</td>
\<td>Do not claim every issue can be automatically fixed.\</td>
\</tr>
\</table>

> **Security note:** Approved test execution is not sandboxed. Tests can access files, networks, and resources available to the current operating-system account.

---

## 🗺️ Future Development

Potential areas for future development:

- 🔎 Expanded project and framework detection
- 📦 Additional dependency-file support
- 🩺 Improved diagnostic coverage
- 📊 Enhanced reporting capabilities
- 🧪 Expanded automated test coverage
- 🖥️ Potential graphical interface

\<sub>These are development directions, not claims of currently implemented functionality.\</sub>

---

## 🤝 Contributing

Contributions, bug reports, and feature suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Run the test suite.
5. Submit a pull request.

- 🐛 [Report an issue](https://github.com/divyapranjolkar/ProjectPilot/issues)
- 💡 [Suggest an improvement](https://github.com/divyapranjolkar/ProjectPilot/issues)

---

## 📜 License

ProjectPilot is open-source software released under the **MIT License**.

See [LICENSE](LICENSE) for details.

---

\<div align="center">

## 🚀 ProjectPilot

### Navigate your Python projects with confidence.

**One toolbox. Every Python project.**

\<br>

\<a href="[https://github.com/divyapranjolkar/ProjectPilot](https://github.com/divyapranjolkar/ProjectPilot)">   \<img src="[https://img.shields.io/badge/EXPLORE_PROJECTPILOT-6366F1?style=for-the-badge&logo=github&logoColor=white](https://img.shields.io/badge/EXPLORE_PROJECTPILOT-6366F1?style=for-the-badge\&logo=github\&logoColor=white)" alt="Explore ProjectPilot"> \</a>

\<br>\<br>

\<sub>Built for developers who want to understand their projects better.\</sub>

\</div>
