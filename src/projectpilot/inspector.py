
import os
from pathlib import Path


EXCLUDED_DIRS = {
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".git",
    ".idea",
    ".vscode",
    "node_modules",
    "build",
    "dist",
    ".pytest_cache",
    ".mypy_cache",
}

DEPENDENCY_FILES = {
    "requirements.txt",
    "pyproject.toml",
    "Pipfile",
    "Pipfile.lock",
    "poetry.lock",
    "environment.yml",
    "environment.yaml",
    "setup.py",
    "setup.cfg",
}


def is_virtual_environment(directory):
    """
    Identify a Python virtual environment using its
    standard configuration or interpreter files.
    """

    directory = Path(directory)

    markers = [
        directory / "pyvenv.cfg",
        directory / "Scripts" / "python.exe",
        directory / "bin" / "python",
        directory / "bin" / "python3",
    ]

    return any(marker.is_file() for marker in markers)


def inspect_project(project_path):
    """
    Inspect a Python project without modifying its files.

    Detects:
    - Project existence
    - Python files
    - Dependency files
    - Virtual environments
    - Project directories

    Excludes virtual environment contents and common
    generated/cache directories from scanning.
    """

    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "exists": root.exists() and root.is_dir(),
        "python_files": [],
        "dependency_files": [],
        "virtual_environments": [],
        "directories": [],
        "errors": [],
    }

    if not report["exists"]:
        report["errors"].append(
            "The specified project directory does not exist."
        )
        return report

    def handle_walk_error(error):
        report["errors"].append(str(error))

    for current_root, directory_names, file_names in os.walk(
        root,
        topdown=True,
        onerror=handle_walk_error,
    ):

        current_path = Path(current_root)

        # Check child directories before excluding them.
        for directory_name in list(directory_names):
            directory_path = current_path / directory_name

            if is_virtual_environment(directory_path):
                relative_path = directory_path.relative_to(root)
                report["virtual_environments"].append(
                    str(relative_path)
                )

        # Prevent traversal into excluded directories.
        directory_names[:] = [
            name
            for name in directory_names
            if name not in EXCLUDED_DIRS
        ]

        # Record project directories.
        for directory_name in directory_names:
            directory_path = current_path / directory_name
            relative_path = directory_path.relative_to(root)

            report["directories"].append(str(relative_path))

        # Inspect files in the current directory.
        for file_name in file_names:
            file_path = current_path / file_name
            relative_path = file_path.relative_to(root)

            if file_path.suffix.lower() == ".py":
                report["python_files"].append(str(relative_path))

            if file_name in DEPENDENCY_FILES:
                report["dependency_files"].append(str(relative_path))

    report["python_files"].sort()
    report["dependency_files"].sort()
    report["virtual_environments"].sort()
    report["directories"].sort()

    return report


def print_report(report):
    """Print a readable project inspection report."""

    print("\n" + "=" * 55)
    print("             PROJECTPILOT INSPECTION")
    print("=" * 55)

    print(f"\nProject path: {report['project_path']}")
    print(f"Project exists: {'Yes' if report['exists'] else 'No'}")

    print("\nPYTHON FILES")
    print("-" * 55)

    if report["python_files"]:
        for file in report["python_files"]:
            print(f"  {file}")
    else:
        print("  No Python files found.")

    print(f"\nTotal Python files: {len(report['python_files'])}")

    print("\nDEPENDENCY FILES")
    print("-" * 55)

    if report["dependency_files"]:
        for file in report["dependency_files"]:
            print(f"  {file}")
    else:
        print("  No dependency files found.")

    print("\nVIRTUAL ENVIRONMENTS")
    print("-" * 55)

    if report["virtual_environments"]:
        for folder in report["virtual_environments"]:
            print(f"  {folder}")
    else:
        print("  No virtual environments found.")

    print("\nPROJECT DIRECTORIES")
    print("-" * 55)

    if report["directories"]:
        for folder in report["directories"]:
            print(f"  {folder}")
    else:
        print("  No directories found.")

    if report["errors"]:
        print("\nINSPECTION WARNINGS")
        print("-" * 55)

        for error in report["errors"]:
            print(f"  {error}")

    print("\n" + "=" * 55)
    print("             INSPECTION COMPLETED")
    print("=" * 55)
