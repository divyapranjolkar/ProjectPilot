
import os
import platform
import sys
from pathlib import Path

from projectpilot.inspector import EXCLUDED_DIRS


def find_project_environments(project_path):
    """
    Find virtual environments inside a project by locating pyvenv.cfg.

    Environment contents are excluded from further scanning.
    """

    root = Path(project_path).expanduser().resolve()
    environments = []

    if not root.exists() or not root.is_dir():
        return environments

    def handle_walk_error(error):
        pass

    for current_root, directory_names, file_names in os.walk(
        root,
        topdown=True,
        onerror=handle_walk_error,
    ):
        current_path = Path(current_root)

        # Handle the unusual case where the project root itself
        # is a virtual environment.
        if current_path == root and "pyvenv.cfg" in file_names:
            environments.append(".")
            directory_names.clear()
            continue

        # Detect virtual environments before excluding their folders.
        for directory_name in list(directory_names):
            directory_path = current_path / directory_name

            if (directory_path / "pyvenv.cfg").is_file():
                environments.append(
                    str(directory_path.relative_to(root))
                )

        # Never traverse inside virtual environments or excluded folders.
        directory_names[:] = [
            name
            for name in directory_names
            if name not in EXCLUDED_DIRS
            and not (current_path / name / "pyvenv.cfg").is_file()
        ]

    return sorted(set(environments))


def inspect_environment(project_path):
    """
    Inspect the Python interpreter currently running ProjectPilot.
    This function does not activate or modify any environment.
    """

    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "project_exists": root.exists() and root.is_dir(),
        "python_version": platform.python_version(),
        "python_executable": str(Path(sys.executable).resolve()),
        "python_prefix": str(Path(sys.prefix).resolve()),
        "python_base_prefix": str(Path(sys.base_prefix).resolve()),
        "is_virtual_environment": (
            Path(sys.prefix).resolve()
            != Path(sys.base_prefix).resolve()
        ),
        "project_environments": [],
        "active_environment": None,
        "active_environment_belongs_to_project": False,
        "status": "unknown",
        "errors": [],
    }

    if not report["project_exists"]:
        report["status"] = "invalid_project"
        report["errors"].append(
            "The specified project directory does not exist."
        )
        return report

    report["project_environments"] = find_project_environments(root)

    active_prefix = Path(sys.prefix).resolve()

    for environment in report["project_environments"]:
        environment_path = (
            root if environment == "."
            else (root / environment).resolve()
        )

        if os.path.normcase(str(active_prefix)) == os.path.normcase(
            str(environment_path)
        ):
            report["active_environment"] = environment
            report["active_environment_belongs_to_project"] = True
            break

    if not report["project_environments"]:
        report["status"] = "no_project_environment"
    elif report["active_environment_belongs_to_project"]:
        report["status"] = "project_environment_active"
    elif report["is_virtual_environment"]:
        report["status"] = "different_environment_active"
    else:
        report["status"] = "global_interpreter_active"

    return report


def print_environment_report(report):
    """Print a readable Python environment inspection report."""

    print("\n" + "=" * 55)
    print("             ENVIRONMENT INSPECTION")
    print("=" * 55)

    print(f"\nProject path: {report['project_path']}")
    print(
        f"Project exists: "
        f"{'Yes' if report['project_exists'] else 'No'}"
    )

    print("\nPYTHON RUNTIME")
    print("-" * 55)
    print(f"Python version: {report['python_version']}")
    print(f"Python executable: {report['python_executable']}")
    print(f"Python prefix: {report['python_prefix']}")
    print(f"Base prefix: {report['python_base_prefix']}")
    print(
        "Running inside virtual environment: "
        f"{'Yes' if report['is_virtual_environment'] else 'No'}"
    )

    print("\nPROJECT VIRTUAL ENVIRONMENTS")
    print("-" * 55)

    if report["project_environments"]:
        for environment in report["project_environments"]:
            print(f"  {environment}")
    else:
        print("  No virtual environments found.")

    print("\nACTIVE ENVIRONMENT")
    print("-" * 55)
    print(f"Active project environment: {report['active_environment'] or 'None'}")
    print(
        "Active interpreter belongs to project: "
        f"{'Yes' if report['active_environment_belongs_to_project'] else 'No'}"
    )

    print("\nENVIRONMENT STATUS")
    print("-" * 55)
    print(f"Status: {report['status']}")

    for error in report["errors"]:
        print(f"Warning: {error}")

    print("\n" + "=" * 55)
    print("           ENVIRONMENT INSPECTION COMPLETED")
    print("=" * 55)
