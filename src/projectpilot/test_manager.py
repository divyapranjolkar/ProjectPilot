
import ast
import configparser
import os
import re
import shlex
import subprocess

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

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

TEST_DIRECTORY_NAMES = {
    "test",
    "tests",
}

PYTEST_CONFIG_FILES = {
    "pytest.ini",
    "tox.ini",
    "setup.cfg",
    "pyproject.toml",
}


def is_test_file(file_name):
    """Check whether a filename follows a common Python test naming pattern."""
    name = Path(file_name).name

    return bool(
        re.match(r"^test_.*\.py$", name)
        or re.match(r"^.*_test\.py$", name)
    )


def _is_inside_test_directory(file_path, project_root):
    """Check whether a file is inside a recognized test directory."""
    try:
        relative_path = Path(file_path).relative_to(project_root)
    except ValueError:
        return False

    return any(
        part.lower() in TEST_DIRECTORY_NAMES
        for part in relative_path.parts[:-1]
    )


def discover_tests(project_path):
    """Discover test directories and Python test files without executing them."""
    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "project_exists": root.exists() and root.is_dir(),
        "test_directories": [],
        "test_files": [],
        "test_directory_count": 0,
        "test_file_count": 0,
        "status": "invalid_project",
        "message": "",
    }

    if not root.exists() or not root.is_dir():
        report["message"] = (
            "The supplied project path does not exist or is not a directory."
        )
        return report

    test_directories = []
    test_files = []

    for current_root, directories, files in os.walk(root):
        current_path = Path(current_root)

        directories[:] = sorted(
            directory
            for directory in directories
            if directory.lower() not in EXCLUDED_DIRS
        )

        for directory in directories:
            if directory.lower() in TEST_DIRECTORY_NAMES:
                directory_path = current_path / directory
                relative_directory = directory_path.relative_to(root)

                test_directories.append(str(relative_directory))

        for file_name in files:
            if not is_test_file(file_name):
                continue

            file_path = current_path / file_name

            if not _is_inside_test_directory(file_path, root):
                continue

            relative_file = file_path.relative_to(root)
            test_files.append(str(relative_file))

    test_directories.sort()
    test_files.sort()

    report.update({
        "test_directories": test_directories,
        "test_files": test_files,
        "test_directory_count": len(test_directories),
        "test_file_count": len(test_files),
        "status": "tests_found" if test_files else "no_tests_found",
        "message": (
            "Test files discovered successfully."
            if test_files
            else "No test files were discovered."
        ),
    })

    return report


def _detect_framework_in_python_file(file_path, warnings=None):
    """Detect unittest and pytest imports using AST without executing code."""
    detected = set()

    try:
        source = Path(file_path).read_text(
            encoding="utf-8-sig",
            errors="replace",
        )
        syntax_tree = ast.parse(source, filename=str(file_path))

    except SyntaxError:
        if warnings is not None:
            warnings.append(
                f"Could not parse Python syntax in {file_path}."
            )
        return detected

    except (OSError, UnicodeError) as error:
        if warnings is not None:
            warnings.append(
                f"Could not read {file_path}: {error}"
            )
        return detected

    for node in ast.walk(syntax_tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                module_name = alias.name.split(".")[0]

                if module_name in {"unittest", "pytest"}:
                    detected.add(module_name)

        elif isinstance(node, ast.ImportFrom):
            if node.module:
                module_name = node.module.split(".")[0]

                if module_name in {"unittest", "pytest"}:
                    detected.add(module_name)

    return detected


def _flatten_toml_keys(data, prefix=""):
    """Return dotted TOML keys for configuration detection."""
    keys = []

    for key, value in data.items():
        dotted_key = f"{prefix}.{key}" if prefix else key
        keys.append(dotted_key)

        if isinstance(value, dict):
            keys.extend(
                _flatten_toml_keys(value, dotted_key)
            )

    return keys


def _detect_pytest_configuration(project_root):
    """Detect pytest configuration in supported configuration files."""
    detected_files = []
    warnings = []

    for file_name in sorted(PYTEST_CONFIG_FILES):
        config_path = project_root / file_name

        if not config_path.is_file():
            continue

        try:
            content = config_path.read_text(
                encoding="utf-8-sig",
                errors="replace",
            )

            if file_name == "pytest.ini":
                detected_files.append(file_name)

            elif file_name == "pyproject.toml":
                try:
                    config_data = tomllib.loads(content)

                    if any(
                        key == "tool.pytest"
                        or key.startswith("tool.pytest.")
                        for key in _flatten_toml_keys(config_data)
                    ):
                        detected_files.append(file_name)

                except tomllib.TOMLDecodeError:
                    warnings.append(
                        f"Could not parse {file_name}."
                    )

            else:
                parser = configparser.ConfigParser(
                    interpolation=None,
                )

                try:
                    parser.read_string(content)
                except configparser.Error:
                    warnings.append(
                        f"Could not parse {file_name}."
                    )
                    continue

                if (
                    parser.has_section("tool:pytest")
                    or parser.has_section("pytest")
                ):
                    detected_files.append(file_name)
                    continue

                if file_name == "tox.ini":
                    for section in parser.sections():
                        commands = parser.get(
                            section,
                            "commands",
                            fallback="",
                        )

                        if re.search(r"\bpytest\b", commands):
                            detected_files.append(file_name)
                            break

        except OSError:
            warnings.append(
                f"Could not read {file_name}."
            )

    return detected_files, warnings


def detect_testing_frameworks(project_path, test_files=None):
    """Detect supported testing frameworks without importing or executing tests."""
    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "project_exists": root.exists() and root.is_dir(),
        "frameworks": [],
        "framework_evidence": {},
        "configuration_files": [],
        "warnings": [],
        "status": "invalid_project",
        "message": "",
    }

    if not root.exists() or not root.is_dir():
        report["message"] = (
            "The supplied project path does not exist or is not a directory."
        )
        return report

    if test_files is None:
        discovery_report = discover_tests(root)
        test_files = discovery_report["test_files"]

    detected_frameworks = set()

    framework_evidence = {
        "unittest": [],
        "pytest": [],
    }

    for test_file in test_files:
        file_path = Path(test_file)

        if not file_path.is_absolute():
            file_path = root / file_path

        try:
            resolved_file = file_path.resolve()
            relative_file = resolved_file.relative_to(root)

        except (ValueError, OSError):
            report["warnings"].append(
                f"Ignored test file outside the project: {test_file}"
            )
            continue

        if not resolved_file.is_file():
            report["warnings"].append(
                f"Test file does not exist: {test_file}"
            )
            continue

        frameworks = _detect_framework_in_python_file(
            resolved_file,
            report["warnings"],
        )

        for framework in frameworks:
            detected_frameworks.add(framework)

            framework_evidence[framework].append(
                str(relative_file)
            )

    configuration_files, configuration_warnings = (
        _detect_pytest_configuration(root)
    )

    report["warnings"].extend(configuration_warnings)

    if configuration_files:
        detected_frameworks.add("pytest")

        framework_evidence["pytest"].extend(
            configuration_files
        )

    frameworks = sorted(detected_frameworks)

    report.update({
        "frameworks": frameworks,
        "framework_evidence": framework_evidence,
        "configuration_files": configuration_files,
    })

    if len(frameworks) > 1:
        report["status"] = "multiple_frameworks_detected"
        report["message"] = (
            "Multiple testing frameworks were detected."
        )

    elif len(frameworks) == 1:
        report["status"] = "framework_detected"
        report["message"] = (
            f"Detected testing framework: {frameworks[0]}"
        )

    elif test_files:
        report["status"] = "framework_unknown"
        report["message"] = (
            "Test files were found, but no supported testing framework "
            "could be identified."
        )

    else:
        report["status"] = "no_framework_detected"
        report["message"] = (
            "No supported testing framework was detected."
        )

    return report


def print_test_discovery_report(report):
    """Print a readable test discovery report."""
    print("\n" + "=" * 60)
    print("TEST DISCOVERY REPORT")
    print("=" * 60)

    print(f"Project: {report['project_path']}")
    print(f"Status: {report['status']}")
    print(f"Message: {report['message']}")

    print("\nTest directories:")
    for directory in report["test_directories"]:
        print(f"  - {directory}")

    print("\nTest files:")
    for file_path in report["test_files"]:
        print(f"  - {file_path}")

    print(f"\nDirectory count: {report['test_directory_count']}")
    print(f"Test file count: {report['test_file_count']}")

    print("=" * 60)


def print_testing_framework_report(report):
    """Print a readable testing framework detection report."""
    print("\n" + "=" * 60)
    print("TESTING FRAMEWORK REPORT")
    print("=" * 60)

    print(f"Project: {report['project_path']}")
    print(f"Status: {report['status']}")
    print(f"Message: {report['message']}")

    print("\nDetected frameworks:")
    if report["frameworks"]:
        for framework in report["frameworks"]:
            print(f"  - {framework}")
    else:
        print("  None")

    print("\nFramework evidence:")
    for framework, evidence in report["framework_evidence"].items():
        print(f"  {framework}:")
        for item in evidence:
            print(f"    - {item}")

    print("\nConfiguration files:")
    for file_name in report["configuration_files"]:
        print(f"  - {file_name}")

    if report["warnings"]:
        print("\nWarnings:")
        for warning in report["warnings"]:
            print(f"  - {warning}")

    print("=" * 60)


def generate_test_command(
    project_path,
    framework_report=None,
    test_path=None,
):
    """Generate a test command without executing it."""
    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "framework": None,
        "test_path": None,
        "command": None,
        "command_arguments": [],
        "generated": False,
        "executed": False,
        "status": "invalid_project",
        "message": "",
    }

    if not root.exists() or not root.is_dir():
        report["message"] = (
            "The supplied project path does not exist or is not a directory."
        )
        return report

    if framework_report is None:
        framework_report = detect_testing_frameworks(root)

    if framework_report.get("project_path") != str(root):
        report["status"] = "invalid_framework_report"
        report["message"] = (
            "The framework report belongs to a different project."
        )
        return report

    if not framework_report.get("project_exists", False):
        report["status"] = "invalid_framework_report"
        report["message"] = (
            "The supplied framework report is invalid."
        )
        return report

    frameworks = framework_report.get("frameworks", [])

    if len(frameworks) > 1:
        report["status"] = "multiple_frameworks_detected"
        report["message"] = (
            "Multiple testing frameworks were detected. "
            "Automatic command generation is disabled."
        )
        return report

    if not frameworks:
        report["status"] = "framework_unknown"
        report["message"] = (
            "No supported testing framework was detected."
        )
        return report

    framework = frameworks[0]

    if framework not in {"unittest", "pytest"}:
        report["status"] = "unsupported_framework"
        report["message"] = (
            f"Unsupported testing framework: {framework}"
        )
        return report

    if test_path is None:
        discovery_report = discover_tests(root)

        if framework == "unittest":
            default_test_path = (
                "tests"
                if (root / "tests").is_dir()
                else "."
            )
        else:
            default_test_path = (
                discovery_report["test_directories"][0]
                if discovery_report["test_directories"]
                else "."
            )

        selected_path = root / default_test_path

    else:
        supplied_path = Path(test_path)

        if supplied_path.is_absolute():
            selected_path = supplied_path
        else:
            selected_path = root / supplied_path

    try:
        selected_path = selected_path.resolve()
        relative_test_path = selected_path.relative_to(root)

    except (ValueError, OSError):
        report["status"] = "invalid_test_path"
        report["message"] = (
            "The test path must remain inside the project directory."
        )
        return report

    if not selected_path.exists():
        report["status"] = "invalid_test_path"
        report["message"] = (
            "The supplied test path does not exist."
        )
        return report

    if not (
        selected_path.is_file()
        or selected_path.is_dir()
    ):
        report["status"] = "invalid_test_path"
        report["message"] = (
            "The supplied test path must be a file or directory."
        )
        return report

    if framework == "unittest" and not selected_path.is_dir():
        report["status"] = "invalid_test_path"
        report["message"] = (
            "Unittest discovery requires a directory, not a single file."
        )
        return report

    if framework == "pytest":
        if (
            selected_path.is_file()
            and selected_path.suffix.lower() != ".py"
        ):
            report["status"] = "invalid_test_path"
            report["message"] = (
                "A pytest file path must point to a Python file."
            )
            return report

    display_test_path = str(relative_test_path)
    command_test_path = relative_test_path.as_posix()

    if framework == "unittest":
        arguments = [
            "python",
            "-m",
            "unittest",
            "discover",
            "-s",
            command_test_path,
            "-v",
        ]

    else:
        arguments = [
            "python",
            "-m",
            "pytest",
            "-v",
            command_test_path,
        ]

    if os.name == "nt":
        command = subprocess.list2cmdline(arguments)
    else:
        command = shlex.join(arguments)

    report.update({
        "framework": framework,
        "test_path": display_test_path,
        "command": command,
        "command_arguments": arguments,
        "generated": True,
        "executed": False,
        "status": "command_generated",
        "message": (
            "Test command generated successfully. "
            "The command has not been executed."
        ),
    })

    return report


def print_test_command_report(report):
    """Print a readable test command generation report."""
    print("\n" + "=" * 60)
    print("TEST COMMAND REPORT")
    print("=" * 60)

    print(f"Project: {report['project_path']}")
    print(f"Framework: {report['framework']}")
    print(f"Test path: {report['test_path']}")
    print(f"Status: {report['status']}")
    print(f"Message: {report['message']}")

    if report["generated"]:
        print(f"\nGenerated command:\n{report['command']}")

    print(f"\nGenerated: {report['generated']}")
    print(f"Executed: {report['executed']}")

    print("=" * 60)
