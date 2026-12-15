import tempfile
import unittest
from pathlib import Path

from projectpilot.test_manager import (
    detect_testing_frameworks,
    discover_tests,
    generate_test_command,
)


class TestFrameworkDetection(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

        self.tests_dir = self.project_path / "tests"
        self.tests_dir.mkdir()

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_test_file(self, content, file_name="test_sample.py"):
        file_path = self.tests_dir / file_name
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def test_detect_pytest_import(self):
        self.create_test_file(
            "import pytest\n\ndef test_example():\n    assert True\n"
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertEqual(report["frameworks"], ["pytest"])
        self.assertEqual(report["status"], "framework_detected")

    def test_detect_unittest_import(self):
        self.create_test_file(
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_example(self):\n"
            "        self.assertTrue(True)\n"
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertEqual(report["frameworks"], ["unittest"])
        self.assertEqual(report["status"], "framework_detected")

    def test_detect_both_frameworks(self):
        self.create_test_file(
            "import unittest\nimport pytest\n"
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertEqual(
            report["frameworks"],
            ["pytest", "unittest"],
        )
        self.assertEqual(
            report["status"],
            "multiple_frameworks_detected",
        )

    def test_detect_pytest_ini(self):
        (self.project_path / "pytest.ini").write_text(
            "[pytest]\naddopts = -ra\n",
            encoding="utf-8",
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertIn("pytest", report["frameworks"])
        self.assertIn("pytest.ini", report["configuration_files"])

    def test_detect_pyproject_pytest_configuration(self):
        (self.project_path / "pyproject.toml").write_text(
            "[tool.pytest.ini_options]\n"
            "testpaths = ['tests']\n",
            encoding="utf-8",
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertIn("pytest", report["frameworks"])
        self.assertIn(
            "pyproject.toml",
            report["configuration_files"],
        )

    def test_detect_setup_cfg_pytest_configuration(self):
        (self.project_path / "setup.cfg").write_text(
            "[tool:pytest]\n"
            "testpaths = tests\n",
            encoding="utf-8",
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertIn("pytest", report["frameworks"])

    def test_unknown_framework_when_no_indicators_exist(self):
        self.create_test_file(
            "def test_example():\n    assert 1 == 1\n"
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertEqual(report["frameworks"], [])
        self.assertEqual(report["status"], "framework_unknown")

    def test_no_framework_when_no_tests_exist(self):
        report = detect_testing_frameworks(self.project_path)

        self.assertEqual(report["frameworks"], [])
        self.assertEqual(
            report["status"],
            "no_framework_detected",
        )

    def test_invalid_project(self):
        missing_path = self.project_path / "missing"

        report = detect_testing_frameworks(missing_path)

        self.assertFalse(report["project_exists"])
        self.assertEqual(report["status"], "invalid_project")

    def test_syntax_error_does_not_crash_detection(self):
        self.create_test_file(
            "import pytest\n"
            "def test_example(:\n"
        )

        report = detect_testing_frameworks(self.project_path)

        self.assertEqual(report["frameworks"], [])
        self.assertEqual(report["status"], "framework_unknown")
        self.assertTrue(report["warnings"])

    def test_source_module_is_not_discovered_as_test(self):
        source_dir = self.project_path / "src" / "sample"
        source_dir.mkdir(parents=True)

        (source_dir / "test_manager.py").write_text(
            "def helper():\n    return True\n",
            encoding="utf-8",
        )

        report = discover_tests(self.project_path)

        self.assertNotIn(
            str(Path("src") / "sample" / "test_manager.py"),
            report["test_files"],
        )

    def test_test_file_inside_source_test_directory_is_discovered(self):
        source_test_dir = (
            self.project_path / "src" / "sample" / "tests"
        )
        source_test_dir.mkdir(parents=True)

        (source_test_dir / "test_sample.py").write_text(
            "import unittest\n",
            encoding="utf-8",
        )

        report = discover_tests(self.project_path)

        self.assertIn(
            str(
                Path("src")
                / "sample"
                / "tests"
                / "test_sample.py"
            ),
            report["test_files"],
        )

    # ---------------------------------------------------------
    # TEST COMMAND GENERATION
    # ---------------------------------------------------------

    def test_generate_unittest_command(self):
        self.create_test_file("import unittest\n")

        report = generate_test_command(self.project_path)

        self.assertEqual(report["status"], "command_generated")
        self.assertEqual(report["framework"], "unittest")
        self.assertIn("python", report["command_arguments"])
        self.assertIn("-m", report["command_arguments"])
        self.assertIn("unittest", report["command_arguments"])
        self.assertIn("discover", report["command_arguments"])
        self.assertIn("-s", report["command_arguments"])
        self.assertIn("tests", report["command_arguments"])
        self.assertIn("-v", report["command_arguments"])
        self.assertFalse(report["executed"])

    def test_generate_pytest_command(self):
        self.create_test_file("import pytest\n")

        report = generate_test_command(self.project_path)

        self.assertEqual(report["status"], "command_generated")
        self.assertEqual(report["framework"], "pytest")
        self.assertIn("pytest", report["command_arguments"])
        self.assertIn("-v", report["command_arguments"])
        self.assertIn("tests", report["command_arguments"])
        self.assertFalse(report["executed"])

    def test_unknown_framework_does_not_generate_command(self):
        self.create_test_file(
            "def test_example():\n    assert True\n"
        )

        report = generate_test_command(self.project_path)

        self.assertEqual(report["status"], "framework_unknown")
        self.assertIsNone(report["command"])

    def test_multiple_frameworks_do_not_generate_command(self):
        self.create_test_file(
            "import unittest\nimport pytest\n"
        )

        report = generate_test_command(self.project_path)

        self.assertEqual(
            report["status"],
            "multiple_frameworks_detected",
        )
        self.assertIsNone(report["command"])

    def test_invalid_project_does_not_generate_command(self):
        missing_path = self.project_path / "missing"

        report = generate_test_command(missing_path)

        self.assertEqual(report["status"], "invalid_project")
        self.assertIsNone(report["command"])

    def test_generate_command_for_custom_test_directory(self):
        self.create_test_file("import unittest\n")

        custom_dir = self.project_path / "custom_tests"
        custom_dir.mkdir()

        report = generate_test_command(
            self.project_path,
            test_path=custom_dir,
        )

        self.assertEqual(report["status"], "command_generated")
        self.assertEqual(report["test_path"], "custom_tests")
        self.assertIn("custom_tests", report["command_arguments"])

    def test_reject_test_path_outside_project(self):
        self.create_test_file("import unittest\n")

        outside_dir = Path(self.temp_dir.name).parent

        report = generate_test_command(
            self.project_path,
            test_path=outside_dir,
        )

        self.assertEqual(report["status"], "invalid_test_path")
        self.assertIsNone(report["command"])

    def test_reject_nonexistent_test_path(self):
        self.create_test_file("import unittest\n")

        report = generate_test_command(
            self.project_path,
            test_path="missing_tests",
        )

        self.assertEqual(report["status"], "invalid_test_path")
        self.assertIsNone(report["command"])

    def test_unittest_rejects_single_file_test_path(self):
        self.create_test_file("import unittest\n")

        report = generate_test_command(
            self.project_path,
            test_path="tests/test_sample.py",
        )

        self.assertEqual(report["status"], "invalid_test_path")
        self.assertIsNone(report["command"])

    def test_pytest_accepts_single_file_test_path(self):
        test_file = self.create_test_file("import pytest\n")

        report = generate_test_command(
            self.project_path,
            test_path=test_file,
        )

        self.assertEqual(report["status"], "command_generated")
        self.assertEqual(
            report["test_path"],
            str(Path("tests") / "test_sample.py"),
        )
        self.assertIn(
            "tests/test_sample.py",
            report["command_arguments"],
        )

    def test_reject_framework_report_from_different_project(self):
        self.create_test_file("import unittest\n")

        other_project = self.project_path / "other"
        other_project.mkdir()

        framework_report = detect_testing_frameworks(
            self.project_path
        )

        report = generate_test_command(
            other_project,
            framework_report=framework_report,
        )

        self.assertEqual(
            report["status"],
            "invalid_framework_report",
        )
        self.assertIsNone(report["command"])

    def test_command_generation_never_executes_tests(self):
        self.create_test_file("import unittest\n")

        report = generate_test_command(self.project_path)

        self.assertFalse(report["executed"])
        self.assertEqual(report["status"], "command_generated")


if __name__ == "__main__":
    unittest.main()