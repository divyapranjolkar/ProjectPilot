
import re
import shutil
import subprocess
import sys
from pathlib import Path


def _build_project_files(project_name):
    """Return the starter files for a new Python project."""

    return {
        "main.py": '''def main():
    return "Hello from your new Python project!"


if __name__ == "__main__":
    print(main())
''',

        "tests/test_main.py": '''import unittest

from main import main


class TestMain(unittest.TestCase):

    def test_main_returns_greeting(self):
        result = main()

        self.assertEqual(
            result,
            "Hello from your new Python project!",
        )


if __name__ == "__main__":
    unittest.main()
''',

        "pyproject.toml": f'''[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "{project_name}"
version = "0.1.0"
description = "A Python project created with ProjectPilot."
requires-python = ">=3.10"
dependencies = []
''',

        "README.md": f'''# {project_name}

A Python project created with ProjectPilot.

## Project structure

- `main.py` - Application entry point.
- `tests/` - Project tests.
- `pyproject.toml` - Project metadata and configuration.
- `.venv/` - Local Python virtual environment.

## Activate the virtual environment

### Windows PowerShell

```powershell
.venv\\Scripts\\Activate.ps1
```

### Windows Command Prompt

```cmd
.venv\\Scripts\\activate.bat
```

### macOS and Linux

```bash
source .venv/bin/activate
```

## Run the application

```bash
python main.py
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Install the project

To install the project in editable mode:

```bash
python -m pip install -e .
```

ProjectPilot creates the project and virtual environment.
It does not automatically install third-party dependencies.
''',

        ".gitignore": '''# Python
__pycache__/
*.py[cod]
*$py.class

# Virtual environments
.venv/
venv/
env/

# Test and coverage files
.pytest_cache/
.coverage
htmlcov/

# Build files
build/
dist/
*.egg-info/

# Editors
.vscode/
.idea/

# Environment variables
.env
.env.*
!.env.example
''',
    }


def create_project(project_path, create_venv=True):
    """Create a new Python project without overwriting existing files."""

    project_path = Path(project_path).expanduser().resolve()

    if project_path.exists():
        raise FileExistsError(
            f"Destination already exists: {project_path}"
        )

    project_name = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "-",
        project_path.name,
    ).strip("-").lower()

    if not project_name:
        raise ValueError(
            "The project directory name must contain letters or numbers."
        )

    files = _build_project_files(project_name)

    try:
        project_path.mkdir(parents=True, exist_ok=False)

        for relative_path, content in files.items():
            file_path = project_path / relative_path

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            file_path.write_text(
                content,
                encoding="utf-8",
            )

        if create_venv:
            venv_path = project_path / ".venv"

            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "venv",
                    str(venv_path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

        return {
            "status": "success",
            "project_name": project_name,
            "project_path": str(project_path),
            "virtual_environment_created": create_venv,
            "created_files": list(files.keys()),
        }

    except Exception:
        if project_path.exists():
            shutil.rmtree(project_path)

        raise
