import os
import subprocess
import time

from pathlib import Path

from projectpilot.dependencies import (
    find_site_packages,
    get_installed_distribution_names,
)

from projectpilot.execution import find_project_interpreters

from projectpilot.test_manager import (
    detect_testing_frameworks,
    generate_test_command,
)


DEFAULT_TIMEOUT = 300
MAX_TIMEOUT = 3600


def _build_command_arguments(python_executable, framework, test_path):
    """Build arguments using the selected project interpreter."""

    if framework == "unittest":
        return [
            python_executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            Path(test_path).as_posix(),
            "-v",
        ]

    if framework == "pytest":
        return [
            python_executable,
            "-m",
            "pytest",
            "-v",
            Path(test_path).as_posix(),
        ]

    return None


def inspect_test_environment(project_path):
    """
    Inspect the project interpreter and testing framework availability.

    This function does not execute the project's Python interpreter,
    import project packages, install packages, or run tests.
    """

    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "project_exists": root.is_dir(),
        "python_executable": None,
        "site_packages": None,
        "framework": None,
        "framework_available": False,
        "installed_frameworks": [],
        "interpreter_status": None,
        "status": "unknown",
        "message": "",
        "warnings": [],
    }

    if not root.is_dir():
        report["status"] = "invalid_project"
        report["message"] = (
            "The specified project directory does not exist."
        )
        return report

    interpreter_report = find_project_interpreters(root)
    report["interpreter_status"] = interpreter_report["status"]

    if interpreter_report["status"] != "interpreter_found":
        report["status"] = interpreter_report["status"]
        report["message"] = (
            "A single project virtual environment is required. "
            f"Interpreter status: {interpreter_report['status']}."
        )
        return report

    python_executable = Path(
        interpreter_report["interpreters"][0]
    ).resolve()

    if not python_executable.is_file():
        report["status"] = "interpreter_not_found"
        report["message"] = (
            "The discovered project Python executable does not exist."
        )
        return report

    report["python_executable"] = str(python_executable)

    environment_path = python_executable.parent.parent
    site_packages = find_site_packages(environment_path)

    if site_packages is None:
        report["status"] = "site_packages_not_found"
        report["message"] = (
            "Could not uniquely locate site-packages in the "
            "selected project environment."
        )
        return report

    report["site_packages"] = str(site_packages)

    try:
        installed = get_installed_distribution_names(site_packages)

    except ValueError as error:
        report["status"] = "environment_inspection_error"
        report["message"] = str(error)
        return report

    report["installed_frameworks"] = sorted(
        framework
        for framework in {"pytest"}
        if framework in installed
    )

    report["status"] = "environment_inspected"
    report["message"] = (
        "The project interpreter and installed package metadata "
        "were inspected successfully."
    )

    return report


def prepare_test_execution(
    project_path,
    test_path=None,
    timeout=DEFAULT_TIMEOUT,
):
    """
    Prepare a validated test execution plan.

    This function never executes tests.
    """

    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "python_executable": None,
        "framework": None,
        "test_path": None,
        "arguments": [],
        "command": None,
        "timeout": timeout,
        "generated": False,
        "executed": False,
        "status": "unknown",
        "message": "",
        "warnings": [
            "Running tests executes project code and may cause side effects."
        ],
    }

    if not root.is_dir():
        report["status"] = "invalid_project"
        report["message"] = (
            "The specified project directory does not exist."
        )
        return report

    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or timeout <= 0
        or timeout > MAX_TIMEOUT
    ):
        report["status"] = "invalid_timeout"
        report["message"] = (
            f"Timeout must be greater than zero and no more than "
            f"{MAX_TIMEOUT} seconds."
        )
        return report

    framework_report = detect_testing_frameworks(root)

    if framework_report["status"] == "multiple_frameworks_detected":
        report["status"] = "multiple_frameworks_detected"
        report["message"] = (
            "Multiple testing frameworks were detected. "
            "Automatic execution is disabled."
        )
        return report

    if framework_report["status"] != "framework_detected":
        report["status"] = framework_report["status"]
        report["message"] = framework_report["message"]
        return report

    command_report = generate_test_command(
        root,
        framework_report=framework_report,
        test_path=test_path,
    )

    if command_report["status"] != "command_generated":
        report["status"] = command_report["status"]
        report["message"] = command_report["message"]
        return report

    environment_report = inspect_test_environment(root)

    if environment_report["status"] != "environment_inspected":
        report["status"] = environment_report["status"]
        report["message"] = environment_report["message"]
        return report

    framework = command_report["framework"]

    if framework == "pytest":
        installed = set(
            environment_report["installed_frameworks"]
        )

        if "pytest" not in installed:
            report["status"] = "framework_not_installed"
            report["message"] = (
                "Pytest was detected in the project configuration or "
                "test files, but its distribution metadata was not "
                "found in the selected project environment."
            )
            return report

    python_executable = environment_report["python_executable"]
    selected_test_path = command_report["test_path"]

    arguments = _build_command_arguments(
        python_executable,
        framework,
        selected_test_path,
    )

    if arguments is None:
        report["status"] = "unsupported_framework"
        report["message"] = (
            f"Unsupported testing framework: {framework}"
        )
        return report

    if os.name == "nt":
        command = subprocess.list2cmdline(arguments)
    else:
        import shlex
        command = shlex.join(arguments)

    report.update({
        "python_executable": python_executable,
        "framework": framework,
        "test_path": selected_test_path,
        "arguments": arguments,
        "command": command,
        "generated": True,
        "executed": False,
        "status": "execution_plan_ready",
        "message": (
            "Test execution plan prepared. Review the command and "
            "approve execution explicitly."
        ),
    })

    return report


def execute_tests(execution_plan, approved=False, timeout=None):
    """
    Execute tests only after explicit approval.

    The execution plan is revalidated before subprocess execution.
    Arbitrary commands supplied through a modified plan are not trusted.

    Test code is not sandboxed. It may access files, networks, and
    other resources available to the current operating-system account.
    """

    report = {
        "project_path": None,
        "python_executable": None,
        "framework": None,
        "test_path": None,
        "command": None,
        "stdout": "",
        "stderr": "",
        "return_code": None,
        "timed_out": False,
        "duration_seconds": None,
        "executed": False,
        "approved": approved is True,
        "status": "unknown",
        "message": "",
    }

    if not isinstance(execution_plan, dict):
        report["status"] = "invalid_execution_plan"
        report["message"] = (
            "A valid ProjectPilot execution plan is required."
        )
        return report

    if approved is not True:
        report["status"] = "approval_required"
        report["message"] = (
            "Tests were not executed. Explicit approval is required. "
            "Call execute_tests(plan, approved=True) only after "
            "reviewing the execution plan."
        )
        return report

    if execution_plan.get("status") != "execution_plan_ready":
        report["status"] = "invalid_execution_plan"
        report["message"] = (
            "The supplied plan is not a ready execution plan."
        )
        return report

    project_path = execution_plan.get("project_path")
    test_path = execution_plan.get("test_path")

    if not project_path or test_path is None:
        report["status"] = "invalid_execution_plan"
        report["message"] = (
            "The execution plan is missing required project or test paths."
        )
        return report

    effective_timeout = (
        execution_plan.get("timeout")
        if timeout is None
        else timeout
    )

    if (
        isinstance(effective_timeout, bool)
        or not isinstance(effective_timeout, (int, float))
        or effective_timeout <= 0
        or effective_timeout > MAX_TIMEOUT
    ):
        report["status"] = "invalid_timeout"
        report["message"] = (
            f"Timeout must be greater than zero and no more than "
            f"{MAX_TIMEOUT} seconds."
        )
        return report

    # Rebuild the plan from current project state.
    fresh_plan = prepare_test_execution(
        project_path,
        test_path=test_path,
        timeout=effective_timeout,
    )

    if fresh_plan["status"] != "execution_plan_ready":
        report["status"] = "plan_revalidation_failed"
        report["message"] = (
            "The execution plan could not be validated against the "
            f"current project state: {fresh_plan['message']}"
        )
        return report

    fields_to_validate = (
        "python_executable",
        "framework",
        "test_path",
        "arguments",
    )

    for field in fields_to_validate:
        if execution_plan.get(field) != fresh_plan.get(field):
            report["status"] = "plan_modified"
            report["message"] = (
                "The execution plan was modified or is no longer valid. "
                "Prepare a new plan and review it before execution."
            )
            return report

    root = Path(fresh_plan["project_path"])

    report.update({
        "project_path": str(root),
        "python_executable": fresh_plan["python_executable"],
        "framework": fresh_plan["framework"],
        "test_path": fresh_plan["test_path"],
        "command": fresh_plan["command"],
    })

    start_time = time.perf_counter()

    try:
        completed = subprocess.run(
            fresh_plan["arguments"],
            cwd=str(root),
            shell=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=effective_timeout,
            check=False,
        )

        duration = time.perf_counter() - start_time

        report.update({
            "stdout": completed.stdout or "",
            "stderr": completed.stderr or "",
            "return_code": completed.returncode,
            "duration_seconds": round(duration, 3),
            "executed": True,
        })

        if completed.returncode == 0:
            report["status"] = "tests_passed"
            report["message"] = (
                "The test process completed successfully."
            )

        else:
            report["status"] = "tests_failed"
            report["message"] = (
                "The test process completed with a non-zero exit code."
            )

    except subprocess.TimeoutExpired as error:
        duration = time.perf_counter() - start_time

        stdout = error.stdout or ""
        stderr = error.stderr or ""

        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")

        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")

        report.update({
            "stdout": stdout,
            "stderr": stderr,
            "duration_seconds": round(duration, 3),
            "timed_out": True,
            "executed": True,
            "status": "execution_timeout",
            "message": (
                f"Test execution exceeded the {effective_timeout}-second "
                "timeout and was terminated."
            ),
        })

    except OSError as error:
        report.update({
            "duration_seconds": round(
                time.perf_counter() - start_time,
                3,
            ),
            "status": "execution_error",
            "message": f"Could not start the test process: {error}",
        })

    return report


def print_test_execution_report(report):
    """Print the test execution result."""

    print("\n" + "=" * 60)
    print("TEST EXECUTION REPORT")
    print("=" * 60)

    print(f"Project: {report['project_path']}")
    print(f"Framework: {report['framework']}")
    print(f"Test path: {report['test_path']}")
    print(f"Python: {report['python_executable']}")
    print(f"Status: {report['status']}")
    print(f"Message: {report['message']}")

    if report["command"]:
        print("\nCommand:")
        print(report["command"])

    if report["duration_seconds"] is not None:
        print(
            f"\nDuration: {report['duration_seconds']} seconds"
        )

    if report["return_code"] is not None:
        print(f"Return code: {report['return_code']}")

    print(f"Approved: {report['approved']}")
    print(f"Executed: {report['executed']}")

    if report["stdout"]:
        print("\nSTANDARD OUTPUT")
        print("-" * 60)
        print(report["stdout"])

    if report["stderr"]:
        print("\nSTANDARD ERROR")
        print("-" * 60)
        print(report["stderr"])

    print("\n" + "=" * 60)