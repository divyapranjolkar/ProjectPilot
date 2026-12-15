
from pathlib import Path

from projectpilot.inspector import inspect_project
from projectpilot.environment import inspect_environment
from projectpilot.dependencies import inspect_dependencies
from projectpilot.execution import discover_entry_points
from projectpilot.test_manager import (
    discover_tests,
    detect_testing_frameworks,
)
from projectpilot.test_executor import inspect_test_environment


def _create_finding(code, severity, category, message, recommendation):
    return {
        "code": code,
        "severity": severity,
        "category": category,
        "message": message,
        "recommendation": recommendation,
    }


def _run_check(name, function, findings):
    try:
        return function()
    except Exception as error:
        findings.append(
            _create_finding(
                code="DIAGNOSTIC_CHECK_FAILED",
                severity="warning",
                category="diagnostics",
                message=f"The {name} check could not be completed: "
                        f"{type(error).__name__}: {error}",
                recommendation=(
                    "Review the affected module and inspect the project "
                    "manually before making changes."
                ),
            )
        )
        return None


def _check_report_errors(report, category, findings):
    if not isinstance(report, dict):
        return

    for error in report.get("errors", []):
        findings.append(
            _create_finding(
                code="INSPECTION_ERROR",
                severity="warning",
                category=category,
                message=str(error),
                recommendation=(
                    "Review this inspection error. Some project information "
                    "may not have been collected."
                ),
            )
        )


def _diagnose_project_inspection(report, findings):
    if not isinstance(report, dict):
        return

    if not report.get("exists", False):
        findings.append(
            _create_finding(
                code="PROJECT_NOT_FOUND",
                severity="error",
                category="project",
                message="The specified project does not exist.",
                recommendation=(
                    "Check the project path and provide an existing "
                    "project directory."
                ),
            )
        )
        return

    if not report.get("python_files"):
        findings.append(
            _create_finding(
                code="NO_PYTHON_FILES",
                severity="warning",
                category="project",
                message="No Python files were discovered in the project.",
                recommendation=(
                    "Check whether the project contains Python source files "
                    "and whether they are stored in supported directories."
                ),
            )
        )


def _diagnose_environment(report, findings):
    if not isinstance(report, dict):
        return

    status = report.get("status")

    if status == "no_project_environment":
        findings.append(
            _create_finding(
                code="NO_PROJECT_ENVIRONMENT",
                severity="warning",
                category="environment",
                message="No project virtual environment was discovered.",
                recommendation=(
                    "Consider creating a project-specific virtual "
                    "environment to isolate dependencies."
                ),
            )
        )

    elif status == "different_environment_active":
        findings.append(
            _create_finding(
                code="DIFFERENT_ENVIRONMENT_ACTIVE",
                severity="warning",
                category="environment",
                message=(
                    "A Python environment is active, but it does not "
                    "belong to this project."
                ),
                recommendation=(
                    "Activate the intended project environment before "
                    "running or installing project dependencies."
                ),
            )
        )

    elif status == "global_interpreter_active":
        findings.append(
            _create_finding(
                code="GLOBAL_INTERPRETER_ACTIVE",
                severity="warning",
                category="environment",
                message="The active Python interpreter is not a virtual environment.",
                recommendation=(
                    "Consider using a project-specific virtual environment "
                    "to avoid dependency conflicts."
                ),
            )
        )

    elif status == "invalid_project":
        findings.append(
            _create_finding(
                code="INVALID_PROJECT_ENVIRONMENT",
                severity="error",
                category="environment",
                message="Environment inspection could not validate the project.",
                recommendation="Verify the project directory and retry inspection.",
            )
        )


def _diagnose_dependencies(report, findings):
    if not isinstance(report, dict):
        return

    status = report.get("status")

    if status == "missing_dependencies":
        missing = report.get("missing_dependencies", [])

        findings.append(
            _create_finding(
                code="MISSING_DEPENDENCIES",
                severity="error",
                category="dependencies",
                message=(
                    "Some declared project dependencies are not installed: "
                    + ", ".join(map(str, missing))
                ),
                recommendation=(
                    "Review the missing packages and install the required "
                    "dependencies manually in the intended project environment."
                ),
            )
        )

    elif status in {
        "ambiguous_environments",
        "ambiguous_environment",
    }:
        findings.append(
            _create_finding(
                code="AMBIGUOUS_DEPENDENCY_ENVIRONMENT",
                severity="warning",
                category="dependencies",
                message=(
                    "Dependency inspection could not confidently select "
                    "one project environment."
                ),
                recommendation=(
                    "Review the project's virtual environments and select "
                    "the intended interpreter."
                ),
            )
        )

    unsupported_files = report.get("unsupported_files", [])

    if unsupported_files:
        findings.append(
            _create_finding(
                code="UNSUPPORTED_DEPENDENCY_FILES",
                severity="warning",
                category="dependencies",
                message=(
                    "Some dependency files are not supported: "
                    + ", ".join(map(str, unsupported_files))
                ),
                recommendation=(
                    "Review these files manually. Their dependencies may "
                    "not have been included in the inspection."
                ),
            )
        )


def _diagnose_entry_points(report, findings):
    if not isinstance(report, dict):
        return

    if report.get("status") == "no_entry_points_found":
        findings.append(
            _create_finding(
                code="NO_ENTRY_POINT",
                severity="info",
                category="execution",
                message=(
                    "No recognized application entry point was discovered. "
                    "This is not necessarily a problem for a Python library."
                ),
                recommendation=(
                    "If this project is intended to be an executable "
                    "application, define or configure its entry point."
                ),
            )
        )


def _diagnose_tests(discovery_report, framework_report, findings):
    if not isinstance(discovery_report, dict):
        return

    test_count = discovery_report.get("test_file_count", 0)

    if test_count == 0:
        findings.append(
            _create_finding(
                code="NO_TEST_FILES",
                severity="warning",
                category="testing",
                message="No supported test files were discovered.",
                recommendation=(
                    "Add tests in a recognized test directory or use "
                    "supported Python test-file naming conventions."
                ),
            )
        )
        return

    if not isinstance(framework_report, dict):
        return

    framework_status = framework_report.get("status")
    frameworks = framework_report.get("frameworks", [])

    if framework_status == "multiple_frameworks_detected":
        findings.append(
            _create_finding(
                code="MULTIPLE_TEST_FRAMEWORKS",
                severity="warning",
                category="testing",
                message=(
                    "More than one testing framework was detected: "
                    + ", ".join(map(str, frameworks))
                ),
                recommendation=(
                    "Review the test suite and decide whether both "
                    "frameworks are intentionally used."
                ),
            )
        )

    elif framework_status in {
        "framework_unknown",
        "no_framework_detected",
    }:
        findings.append(
            _create_finding(
                code="TEST_FRAMEWORK_UNKNOWN",
                severity="warning",
                category="testing",
                message=(
                    "Test files were discovered, but the testing framework "
                    "could not be identified confidently."
                ),
                recommendation=(
                    "Review test imports and configuration files. "
                    "Static detection cannot identify every test framework."
                ),
            )
        )


def _diagnose_test_environment(report, findings):
    if not isinstance(report, dict):
        return

    interpreter_status = report.get("interpreter_status")

    if interpreter_status != "interpreter_found":
        findings.append(
            _create_finding(
                code="TEST_INTERPRETER_UNAVAILABLE",
                severity="error",
                category="testing",
                message=(
                    "A usable project interpreter was not found for "
                    "test execution."
                ),
                recommendation=(
                    "Review the project's virtual environments and "
                    "configure a valid Python interpreter."
                ),
            )
        )


def diagnose_project(project_path):
    """
    Inspect a Python project and return structured diagnostic findings.

    This function is read-only. It does not install packages, modify files,
    or execute application or test code.
    """

    root = Path(project_path).expanduser()

    findings = []

    if not root.exists() or not root.is_dir():
        findings.append(
            _create_finding(
                code="PROJECT_NOT_FOUND",
                severity="error",
                category="project",
                message="The specified project directory does not exist.",
                recommendation=(
                    "Check the project path and provide an existing "
                    "project directory."
                ),
            )
        )

        return {
            "project_path": str(root),
            "status": "diagnostics_failed",
            "finding_count": len(findings),
            "error_count": 1,
            "warning_count": 0,
            "info_count": 0,
            "findings": findings,
        }

    project_report = _run_check(
        "project inspection",
        lambda: inspect_project(str(root)),
        findings,
    )

    environment_report = _run_check(
        "environment inspection",
        lambda: inspect_environment(str(root)),
        findings,
    )

    dependency_report = _run_check(
        "dependency inspection",
        lambda: inspect_dependencies(str(root)),
        findings,
    )

    entry_point_report = _run_check(
        "entry point discovery",
        lambda: discover_entry_points(str(root)),
        findings,
    )

    test_discovery_report = _run_check(
        "test discovery",
        lambda: discover_tests(str(root)),
        findings,
    )

    framework_report = _run_check(
        "test framework detection",
        lambda: detect_testing_frameworks(str(root)),
        findings,
    )

    test_environment_report = _run_check(
        "test environment inspection",
        lambda: inspect_test_environment(str(root)),
        findings,
    )

    _check_report_errors(
        project_report,
        "project",
        findings,
    )

    _check_report_errors(
        environment_report,
        "environment",
        findings,
    )

    _check_report_errors(
        dependency_report,
        "dependencies",
        findings,
    )

    _check_report_errors(
        entry_point_report,
        "execution",
        findings,
    )

    _check_report_errors(
        test_environment_report,
        "testing",
        findings,
    )

    _diagnose_project_inspection(project_report, findings)
    _diagnose_environment(environment_report, findings)
    _diagnose_dependencies(dependency_report, findings)
    _diagnose_entry_points(entry_point_report, findings)

    _diagnose_tests(
        test_discovery_report,
        framework_report,
        findings,
    )

    _diagnose_test_environment(
        test_environment_report,
        findings,
    )

    error_count = sum(
        finding["severity"] == "error"
        for finding in findings
    )

    warning_count = sum(
        finding["severity"] == "warning"
        for finding in findings
    )

    info_count = sum(
        finding["severity"] == "info"
        for finding in findings
    )

    return {
        "project_path": str(root.resolve()),
        "status": "diagnostics_completed",
        "finding_count": len(findings),
        "error_count": error_count,
        "warning_count": warning_count,
        "info_count": info_count,
        "findings": findings,
    }


def print_diagnostic_report(report):
    """Print a readable diagnostic report."""

    if not isinstance(report, dict):
        print("Invalid diagnostic report.")
        return

    print("\n" + "=" * 65)
    print("                 PROJECTPILOT DIAGNOSTICS")
    print("=" * 65)

    print(f"\nProject path: {report.get('project_path', 'Unknown')}")
    print(f"Status: {report.get('status', 'Unknown')}")

    print("\nDIAGNOSTIC SUMMARY")
    print("-" * 65)

    print(f"Total findings: {report.get('finding_count', 0)}")
    print(f"Errors: {report.get('error_count', 0)}")
    print(f"Warnings: {report.get('warning_count', 0)}")
    print(f"Information: {report.get('info_count', 0)}")

    print("\nFINDINGS")
    print("-" * 65)

    findings = report.get("findings", [])

    if not findings:
        print("No diagnostic findings.")
    else:
        for index, finding in enumerate(findings, start=1):
            print(f"\n{index}. [{finding.get('severity', 'unknown').upper()}]")
            print(f"   Code: {finding.get('code', 'UNKNOWN')}")
            print(f"   Category: {finding.get('category', 'unknown')}")
            print(f"   Message: {finding.get('message', '')}")
            print(
                "   Recommendation: "
                f"{finding.get('recommendation', '')}"
            )

    print("\n" + "=" * 65)
    print("              DIAGNOSTICS COMPLETED")
    print("=" * 65)
