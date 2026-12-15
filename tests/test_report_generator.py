
import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from projectpilot.report_generator import (
    generate_project_report,
    render_json_report,
    render_markdown_report,
    print_project_report,
    save_project_report,
)


class TestReportGenerator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def configure_successful_reports(self):
        return {
            "project": {
                "project_path": str(self.project_path),
                "exists": True,
                "python_files": ["src/main.py"],
                "errors": [],
            },
            "environment": {
                "project_path": str(self.project_path),
                "status": "project_environment_active",
                "errors": [],
            },
            "dependencies": {
                "project_path": str(self.project_path),
                "status": "no_declared_dependencies",
                "missing_dependencies": [],
                "errors": [],
            },
            "entry_points": {
                "project_path": str(self.project_path),
                "status": "entry_points_found",
                "entry_points": ["main.py"],
                "errors": [],
            },
            "tests": {
                "project_path": str(self.project_path),
                "status": "tests_found",
                "test_file_count": 1,
                "test_files": ["tests/test_sample.py"],
            },
            "test_framework": {
                "project_path": str(self.project_path),
                "status": "framework_detected",
                "frameworks": ["unittest"],
            },
            "test_environment": {
                "project_path": str(self.project_path),
                "status": "environment_inspected",
                "interpreter_status": "interpreter_found",
            },
        }

    def patch_report_functions(self, reports):
        return (
            patch(
                "projectpilot.report_generator.inspect_project",
                return_value=reports["project"],
            ),
            patch(
                "projectpilot.report_generator.inspect_environment",
                return_value=reports["environment"],
            ),
            patch(
                "projectpilot.report_generator.inspect_dependencies",
                return_value=reports["dependencies"],
            ),
            patch(
                "projectpilot.report_generator.discover_entry_points",
                return_value=reports["entry_points"],
            ),
            patch(
                "projectpilot.report_generator.discover_tests",
                return_value=reports["tests"],
            ),
            patch(
                "projectpilot.report_generator.detect_testing_frameworks",
                return_value=reports["test_framework"],
            ),
            patch(
                "projectpilot.report_generator.inspect_test_environment",
                return_value=reports["test_environment"],
            ),
            patch(
                "projectpilot.report_generator.diagnose_project",
                return_value={
                    "status": "diagnostics_completed",
                    "finding_count": 0,
                    "error_count": 0,
                    "warning_count": 0,
                    "info_count": 0,
                    "findings": [],
                },
            ),
        )

    def test_generate_complete_project_report(self):
        reports = self.configure_successful_reports()
        patches = self.patch_report_functions(reports)

        with patches[0], patches[1], patches[2], patches[3], \
             patches[4], patches[5], patches[6], patches[7]:
            report = generate_project_report(self.project_path)

        self.assertEqual(
            report["status"],
            "report_completed",
        )

        self.assertEqual(
            set(report["sections"].keys()),
            {
                "project",
                "environment",
                "dependencies",
                "entry_points",
                "tests",
                "test_framework",
                "test_environment",
            },
        )

        self.assertEqual(
            report["sections"]["environment"]["status"],
            "project_environment_active",
        )

        self.assertEqual(
            report["diagnostics"]["status"],
            "diagnostics_completed",
        )

    def test_missing_project_returns_failed_report(self):
        missing_path = self.project_path / "missing"

        report = generate_project_report(missing_path)

        self.assertEqual(
            report["status"],
            "report_failed",
        )

        self.assertEqual(
            report["diagnostics"]["findings"][0]["code"],
            "PROJECT_NOT_FOUND",
        )

    def test_section_exception_is_reported(self):
        reports = self.configure_successful_reports()
        patches = self.patch_report_functions(reports)

        with (
            patch(
                "projectpilot.report_generator.inspect_project",
                side_effect=RuntimeError("Inspection failed"),
            ),
            patches[1],
            patches[2],
            patches[3],
            patches[4],
            patches[5],
            patches[6],
            patches[7],
        ):
            report = generate_project_report(self.project_path)

        self.assertEqual(
            report["status"],
            "report_completed_with_errors",
        )

        self.assertEqual(
            report["sections"]["project"]["status"],
            "section_failed",
        )

        self.assertEqual(
            report["collection_errors"][0]["section"],
            "project",
        )

    def test_json_report_is_valid(self):
        report = {
            "schema_version": "1.0",
            "project_path": str(self.project_path),
            "status": "report_completed",
            "sections": {},
            "diagnostics": {},
            "collection_errors": [],
        }

        content = render_json_report(report)
        decoded = json.loads(content)

        self.assertEqual(decoded, report)

    def test_json_report_rejects_invalid_input(self):
        with self.assertRaises(TypeError):
            render_json_report("invalid")

    def test_json_report_rejects_invalid_indent(self):
        report = {"status": "report_completed"}

        with self.assertRaises(ValueError):
            render_json_report(report, indent=-1)

    def test_markdown_report_contains_sections(self):
        report = {
            "schema_version": "1.0",
            "project_path": str(self.project_path),
            "status": "report_completed",
            "sections": {
                "environment": {
                    "status": "project_environment_active",
                },
                "dependencies": {
                    "status": "no_declared_dependencies",
                },
            },
            "diagnostics": {
                "finding_count": 0,
                "findings": [],
            },
            "collection_errors": [],
        }

        content = render_markdown_report(report)

        self.assertIn("# ProjectPilot Project Report", content)
        self.assertIn("## Environment", content)
        self.assertIn("## Dependencies", content)
        self.assertIn("## Diagnostics", content)

    def test_save_json_report(self):
        report = {
            "schema_version": "1.0",
            "status": "report_completed",
        }

        output_path = self.project_path / "reports" / "report.json"

        result = save_project_report(
            report,
            output_path,
            format="json",
        )

        self.assertTrue(result["saved"])
        self.assertTrue(output_path.exists())

        saved_data = json.loads(
            output_path.read_text(encoding="utf-8")
        )

        self.assertEqual(saved_data, report)

    def test_save_markdown_report(self):
        report = {
            "project_path": str(self.project_path),
            "status": "report_completed",
            "sections": {},
            "diagnostics": {},
            "collection_errors": [],
        }

        output_path = self.project_path / "report.md"

        result = save_project_report(
            report,
            output_path,
            format="markdown",
        )

        self.assertTrue(result["saved"])
        self.assertTrue(output_path.exists())

        content = output_path.read_text(encoding="utf-8")

        self.assertIn(
            "# ProjectPilot Project Report",
            content,
        )

    def test_save_rejects_unsupported_format(self):
        with self.assertRaises(ValueError):
            save_project_report(
                {},
                self.project_path / "report.txt",
                format="txt",
            )

    def test_save_rejects_directory_as_output(self):
        directory = self.project_path / "existing"
        directory.mkdir()

        with self.assertRaises(ValueError):
            save_project_report(
                {},
                directory,
                format="json",
            )

    def test_print_project_report(self):
        report = {
            "project_path": str(self.project_path),
            "status": "report_completed",
            "sections": {
                "project": {
                    "status": "inspection_completed",
                },
            },
            "diagnostics": {
                "finding_count": 0,
                "error_count": 0,
                "warning_count": 0,
                "info_count": 0,
                "findings": [],
            },
            "collection_errors": [],
        }

        print_project_report(report)


if __name__ == "__main__":
    unittest.main()
