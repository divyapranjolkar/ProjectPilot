
import ast
import os
import shlex
import subprocess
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

ENTRY_POINT_NAMES = {
    "app.py": "application",
    "main.py": "main",
    "run.py": "runner",
    "server.py": "server",
    "manage.py": "management",
}

FRAMEWORK_MODULES = {
    "streamlit": "streamlit",
    "flask": "flask",
    "fastapi": "fastapi",
    "django": "django",
}


def detect_application_type(file_path):
    """Detect frameworks using AST parsing without executing the file."""

    file_path = Path(file_path)

    result = {
        "application_type": "unknown",
        "detected_frameworks": [],
        "detection_error": None,
    }

    try:
        source = file_path.read_text(encoding="utf-8-sig")
        syntax_tree = ast.parse(source, filename=str(file_path))

    except (OSError, UnicodeError, SyntaxError) as error:
        result["detection_error"] = str(error)
        return result

    detected = set()

    for node in ast.walk(syntax_tree):

        if isinstance(node, ast.Import):
            for alias in node.names:
                module_name = alias.name.split(".")[0]

                if module_name in FRAMEWORK_MODULES:
                    detected.add(FRAMEWORK_MODULES[module_name])

        elif isinstance(node, ast.ImportFrom) and node.module:
            module_name = node.module.split(".")[0]

            if module_name in FRAMEWORK_MODULES:
                detected.add(FRAMEWORK_MODULES[module_name])

    frameworks = sorted(detected)

    result["detected_frameworks"] = frameworks

    if len(frameworks) == 1:
        result["application_type"] = frameworks[0]

    elif len(frameworks) > 1:
        result["application_type"] = "multiple_frameworks"

    else:
        result["application_type"] = "standard_python"

    return result


def discover_entry_points(project_path):
    """Discover Python entry points without executing them."""

    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "project_exists": root.exists() and root.is_dir(),
        "entry_points": [],
        "errors": [],
        "status": "unknown",
    }

    if not report["project_exists"]:
        report["status"] = "invalid_project"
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

        filtered_directories = []

        for name in directory_names:
            child_path = current_path / name

            # Detect virtual environments before excluding them.
            if (child_path / "pyvenv.cfg").is_file():
                continue

            if name in EXCLUDED_DIRS:
                continue

            filtered_directories.append(name)

        directory_names[:] = filtered_directories

        for file_name in sorted(file_names):

            if file_name not in ENTRY_POINT_NAMES:
                continue

            file_path = current_path / file_name
            detection = detect_application_type(file_path)

            report["entry_points"].append({
                "name": file_name,
                "type": ENTRY_POINT_NAMES[file_name],
                "path": str(file_path),
                "relative_path": str(file_path.relative_to(root)),
                "application_type": detection["application_type"],
                "detected_frameworks": detection["detected_frameworks"],
                "detection_error": detection["detection_error"],
            })

    report["entry_points"].sort(
        key=lambda item: item["relative_path"].lower()
    )

    if report["errors"]:
        report["status"] = "inspection_errors"

    elif report["entry_points"]:
        report["status"] = "entry_points_found"

    else:
        report["status"] = "no_entry_points_found"

    return report


def find_project_interpreters(project_path):
    """
    Find Python executables belonging to project virtual environments.

    Detects pyvenv.cfg before excluding environment directories.
    Does not execute the discovered interpreters.
    """

    root = Path(project_path).expanduser().resolve()

    result = {
        "project_path": str(root),
        "interpreters": [],
        "status": "unknown",
        "errors": [],
    }

    if not root.is_dir():
        result["status"] = "invalid_project"
        result["errors"].append(
            "The specified project directory does not exist."
        )
        return result

    def handle_walk_error(error):
        result["errors"].append(str(error))

    for current_root, directory_names, _ in os.walk(
        root,
        topdown=True,
        onerror=handle_walk_error,
    ):
        current_path = Path(current_root)

        directories_to_scan = []

        for name in directory_names:
            child_path = current_path / name

            # Check for virtual environments before excluding their names.
            if (child_path / "pyvenv.cfg").is_file():

                if os.name == "nt":
                    executable = child_path / "Scripts" / "python.exe"
                else:
                    executable = child_path / "bin" / "python"

                if executable.is_file():
                    result["interpreters"].append(str(executable))

                # Never scan inside the virtual environment.
                continue

            if name in EXCLUDED_DIRS:
                continue

            directories_to_scan.append(name)

        directory_names[:] = directories_to_scan

    result["interpreters"].sort(key=str.lower)

    if result["errors"]:
        result["status"] = "inspection_errors"

    elif len(result["interpreters"]) == 1:
        result["status"] = "interpreter_found"

    elif len(result["interpreters"]) > 1:
        result["status"] = "ambiguous_environments"

    else:
        result["status"] = "no_project_environment"

    return result


def generate_launch_command(project_path, entry_point):
    """
    Generate a launch command using the target project's interpreter.

    Supports Streamlit and standard Python applications.

    Does not execute the generated command.
    """

    root = Path(project_path).expanduser().resolve()

    result = {
        "project_path": str(root),
        "entry_point": None,
        "python_executable": None,
        "command": None,
        "arguments": [],
        "application_type": None,
        "status": "unknown",
        "message": "",
        "executed": False,
    }

    if not root.is_dir():
        result["status"] = "invalid_project"
        result["message"] = (
            "The specified project directory does not exist."
        )
        return result

    if not isinstance(entry_point, dict) or not entry_point.get("path"):
        result["status"] = "invalid_entry_point"
        result["message"] = (
            "A discovered entry-point record is required."
        )
        return result

    entry_path = Path(
        entry_point["path"]
    ).expanduser().resolve()

    try:
        entry_path.relative_to(root)

    except ValueError:
        result["status"] = "entry_point_outside_project"
        result["message"] = (
            "The entry point is outside the specified project directory."
        )
        return result

    if not entry_path.is_file() or entry_path.suffix.lower() != ".py":
        result["status"] = "invalid_entry_point"
        result["message"] = (
            "The entry point must be an existing Python file."
        )
        return result

    result["entry_point"] = str(entry_path)

    application_type = entry_point.get("application_type")
    result["application_type"] = application_type

    # Validate the framework before looking for an environment.
    if application_type not in {"streamlit", "standard_python"}:
        result["status"] = "manual_configuration_required"
        result["message"] = (
            "Automatic command generation is not supported for "
            f"application type: {application_type!r}."
        )
        return result

    environment_report = find_project_interpreters(root)

    if environment_report["status"] != "interpreter_found":
        result["status"] = environment_report["status"]
        result["message"] = (
            "A single project virtual environment is required. "
            f"Environment status: {environment_report['status']}."
        )
        return result

    python_executable = environment_report["interpreters"][0]

    result["python_executable"] = python_executable

    if application_type == "streamlit":

        arguments = [
            python_executable,
            "-m",
            "streamlit",
            "run",
            str(entry_path),
        ]

    else:

        arguments = [
            python_executable,
            str(entry_path),
        ]

    if os.name == "nt":
        command = subprocess.list2cmdline(arguments)

    else:
        command = shlex.join(arguments)

    result["arguments"] = arguments
    result["command"] = command
    result["status"] = "command_generated"
    result["message"] = (
        "Launch command generated. Review it before running."
    )

    return result


def print_execution_report(report):
    """Print discovered entry points and detected application types."""

    print("\n" + "=" * 60)
    print("               EXECUTION DISCOVERY")
    print("=" * 60)

    print(f"\nProject path: {report['project_path']}")

    print(
        f"Project exists: "
        f"{'Yes' if report['project_exists'] else 'No'}"
    )

    print("\nDISCOVERED ENTRY POINTS")
    print("-" * 60)

    if report["entry_points"]:

        for index, entry in enumerate(report["entry_points"], start=1):

            print(f"\n{index}. {entry['name']}")
            print(f"   Entry point type: {entry['type']}")
            print(f"   Application type: {entry['application_type']}")

            if entry["detected_frameworks"]:
                print(
                    "   Detected frameworks: "
                    + ", ".join(entry["detected_frameworks"])
                )

            print(f"   Relative path: {entry['relative_path']}")
            print(f"   Full path: {entry['path']}")

            if entry["detection_error"]:
                print(
                    "   Detection warning: "
                    f"{entry['detection_error']}"
                )

    else:
        print("  No supported entry points found.")

    print("\nDISCOVERY STATUS")
    print("-" * 60)

    print(f"Status: {report['status']}")

    if report["errors"]:
        print("\nERRORS")
        print("-" * 60)

        for error in report["errors"]:
            print(f"  {error}")

    print("\n" + "=" * 60)
    print("             DISCOVERY COMPLETED")
    print("=" * 60)
