
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from projectpilot.diagnostics import (
    diagnose_project,
    print_diagnostic_report,
)


class TestDiagnosticEngine(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def configure_successful_reports(self):
        project_report = {
            "project_path": str(self.project_path),
            "exists": True,
            "python_files": ["src/main.py"],
            "errors": [],
        }

        environment_report = {
            "project_path": str(self.project_path),
            "status": "project_environment_active",
            "errors": [],
        }

        dependency_report = {
            "project_path": str(self.project_path),
            "status": "no_declared_dependencies",
            "missing_dependencies": [],
            "unsupported_files": [],
            "errors": [],
        }

        entry_point_report = {
            "project_path": str(self.project_path),
            "status": "entry_points_found",
            "entry_points": ["main.py"],
            "errors": [],
        }

        test_discovery_report = {
            "project_path": str(self.project_path),
            "test_file_count": 1,
            "test_files": ["tests/test_sample.py"],
            "status": "tests_found",
        }

        framework_report = {
            "project_path": str(self.project_path),
            "frameworks": ["unittest"],
            "status": "framework_detected",
            "warnings": [],
        }

        test_environment_report = {
            "project_path": str(self.project_path),
            "interpreter_status": "interpreter_found",
            "framework": None,
            "framework_available": False,
            "status": "environment_inspected",
            "warnings": [],
        }

        return (
            project_report,
            environment_report,
            dependency_report,
            entry_point_report,
            test_discovery_report,
            framework_report,
            test_environment_report,
        )

    def test_successful_diagnostics(self):
        reports = self.configure_successful_reports()

        with (
            patch(
                "projectpilot.diagnostics.inspect_project",
                return_value=reports[0],
            ),
            patch(
                "projectpilot.diagnostics.inspect_environment",
                return_value=reports[1],
            ),
            patch(
                "projectpilot.diagnostics.inspect_dependencies",
                return_value=reports[2],
            ),
            patch(
                "projectpilot.diagnostics.discover_entry_points",
                return_value=reports[3],
            ),
            patch(
                "projectpilot.diagnostics.discover_tests",
                return_value=reports[4],
            ),
            patch(
                "projectpilot.diagnostics.detect_testing_frameworks",
                return_value=reports[5],
            ),
            patch(
                "projectpilot.diagnostics.inspect_test_environment",
                return_value=reports[6],
            ),
        ):
            report = diagnose_project(self.project_path)

        self.assertEqual(
            report["status"],
            "diagnostics_completed",
        )

        self.assertEqual(report["error_count"], 0)
        self.assertEqual(report["warning_count"], 0)
        self.assertEqual(report["info_count"], 0)

    def test_missing_project(self):
        missing_path = self.project_path / "missing"

        report = diagnose_project(missing_path)

        self.assertEqual(
            report["status"],
            "diagnostics_failed",
        )

        self.assertEqual(report["error_count"], 1)

        self.assertEqual(
            report["findings"][0]["code"],
            "PROJECT_NOT_FOUND",
        )

    def test_missing_dependencies_are_reported(self):
        reports = list(self.configure_successful_reports())

        reports[2]["status"] = "missing_dependencies"
        reports[2]["missing_dependencies"] = [
            "requests",
            "flask",
        ]

        with (
            patch(
                "projectpilot.diagnostics.inspect_project",
                return_value=reports[0],
            ),
            patch(
                "projectpilot.diagnostics.inspect_environment",
                return_value=reports[1],
            ),
            patch(
                "projectpilot.diagnostics.inspect_dependencies",
                return_value=reports[2],
            ),
            patch(
                "projectpilot.diagnostics.discover_entry_points",
                return_value=reports[3],
            ),
            patch(
                "projectpilot.diagnostics.discover_tests",
                return_value=reports[4],
            ),
            patch(
                "projectpilot.diagnostics.detect_testing_frameworks",
                return_value=reports[5],
            ),
            patch(
                "projectpilot.diagnostics.inspect_test_environment",
                return_value=reports[6],
            ),
        ):
            report = diagnose_project(self.project_path)

        finding_codes = [
            finding["code"]
            for finding in report["findings"]
        ]

        self.assertIn(
            "MISSING_DEPENDENCIES",
            finding_codes,
        )

        self.assertEqual(report["error_count"], 1)

    def test_no_entry_point_is_information_not_error(self):
        reports = list(self.configure_successful_reports())

        reports[3]["status"] = "no_entry_points_found"
        reports[3]["entry_points"] = []

        with (
            patch(
                "projectpilot.diagnostics.inspect_project",
                return_value=reports[0],
            ),
            patch(
                "projectpilot.diagnostics.inspect_environment",
                return_value=reports[1],
            ),
            patch(
                "projectpilot.diagnostics.inspect_dependencies",
                return_value=reports[2],
            ),
            patch(
                "projectpilot.diagnostics.discover_entry_points",
                return_value=reports[3],
            ),
            patch(
                "projectpilot.diagnostics.discover_tests",
                return_value=reports[4],
            ),
            patch(
                "projectpilot.diagnostics.detect_testing_frameworks",
                return_value=reports[5],
            ),
            patch(
                "projectpilot.diagnostics.inspect_test_environment",
                return_value=reports[6],
            ),
        ):
            report = diagnose_project(self.project_path)

        finding = next(
            item
            for item in report["findings"]
            if item["code"] == "NO_ENTRY_POINT"
        )

        self.assertEqual(finding["severity"], "info")
        self.assertEqual(report["error_count"], 0)

    def test_unknown_framework_is_reported_as_warning(self):
        reports = list(self.configure_successful_reports())

        reports[5]["frameworks"] = []
        reports[5]["status"] = "framework_unknown"

        with (
            patch(
                "projectpilot.diagnostics.inspect_project",
                return_value=reports[0],
            ),
            patch(
                "projectpilot.diagnostics.inspect_environment",
                return_value=reports[1],
            ),
            patch(
                "projectpilot.diagnostics.inspect_dependencies",
                return_value=reports[2],
            ),
            patch(
                "projectpilot.diagnostics.discover_entry_points",
                return_value=reports[3],
            ),
            patch(
                "projectpilot.diagnostics.discover_tests",
                return_value=reports[4],
            ),
            patch(
                "projectpilot.diagnostics.detect_testing_frameworks",
                return_value=reports[5],
            ),
            patch(
                "projectpilot.diagnostics.inspect_test_environment",
                return_value=reports[6],
            ),
        ):
            report = diagnose_project(self.project_path)

        finding_codes = [
            finding["code"]
            for finding in report["findings"]
        ]

        self.assertIn(
            "TEST_FRAMEWORK_UNKNOWN",
            finding_codes,
        )

        self.assertGreaterEqual(report["warning_count"], 1)

    def test_check_exception_does_not_crash_diagnostics(self):
        reports = self.configure_successful_reports()

        with (
            patch(
                "projectpilot.diagnostics.inspect_project",
                side_effect=RuntimeError("Inspection failed"),
            ),
            patch(
                "projectpilot.diagnostics.inspect_environment",
                return_value=reports[1],
            ),
            patch(
                "projectpilot.diagnostics.inspect_dependencies",
                return_value=reports[2],
            ),
            patch(
                "projectpilot.diagnostics.discover_entry_points",
                return_value=reports[3],
            ),
            patch(
                "projectpilot.diagnostics.discover_tests",
                return_value=reports[4],
            ),
            patch(
                "projectpilot.diagnostics.detect_testing_frameworks",
                return_value=reports[5],
            ),
            patch(
                "projectpilot.diagnostics.inspect_test_environment",
                return_value=reports[6],
            ),
        ):
            report = diagnose_project(self.project_path)

        finding_codes = [
            finding["code"]
            for finding in report["findings"]
        ]

        self.assertIn(
            "DIAGNOSTIC_CHECK_FAILED",
            finding_codes,
        )

        self.assertEqual(
            report["status"],
            "diagnostics_completed",
        )

    def test_print_diagnostic_report(self):
        report = {
            "project_path": str(self.project_path),
            "status": "diagnostics_completed",
            "finding_count": 1,
            "error_count": 0,
            "warning_count": 1,
            "info_count": 0,
            "findings": [
                {
                    "code": "NO_TEST_FILES",
                    "severity": "warning",
                    "category": "testing",
                    "message": "No tests found.",
                    "recommendation": "Add test files.",
                }
            ],
        }

        print_diagnostic_report(report)


if __name__ == "__main__":
    unittest.main()
