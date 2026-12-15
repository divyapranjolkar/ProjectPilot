import tempfile
import unittest
import subprocess

from pathlib import Path
from unittest.mock import patch, Mock

from projectpilot.test_executor import (
    inspect_test_environment,
    prepare_test_execution,
    execute_tests,
)


class TestTestExecutor(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

        self.tests_dir = self.project_path / "tests"
        self.tests_dir.mkdir()

        self.environment_path = self.project_path / ".venv"
        self.environment_path.mkdir()

        (self.environment_path / "pyvenv.cfg").write_text(
            "home = test\n",
            encoding="utf-8",
        )

        self.scripts_dir = self.environment_path / "Scripts"
        self.scripts_dir.mkdir()

        self.python_executable = self.scripts_dir / "python.exe"
        self.python_executable.write_text(
            "",
            encoding="utf-8",
        )

        self.site_packages = (
            self.environment_path / "Lib" / "site-packages"
        )
        self.site_packages.mkdir(parents=True)

        self.default_test_file = self.tests_dir / "test_sample.py"
        self.default_test_file.write_text(
            "import unittest\n\n"
            "class SampleTests(unittest.TestCase):\n"
            "    def test_example(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_pytest_metadata(self):
        metadata = (
            self.site_packages / "pytest-1.0.dist-info"
        )
        metadata.mkdir()

        (metadata / "METADATA").write_text(
            "Metadata-Version: 2.1\n"
            "Name: pytest\n"
            "Version: 1.0\n",
            encoding="utf-8",
        )

    def create_pytest_file(self):
        self.default_test_file.unlink()

        test_file = self.tests_dir / "test_pytest.py"
        test_file.write_text(
            "import pytest\n",
            encoding="utf-8",
        )
        return test_file

    def test_inspect_environment_finds_project_interpreter(self):
        report = inspect_test_environment(self.project_path)

        self.assertEqual(
            report["status"],
            "environment_inspected",
        )
        self.assertEqual(
            report["python_executable"],
            str(self.python_executable.resolve()),
        )

    def test_prepare_unittest_execution_plan(self):
        report = prepare_test_execution(self.project_path)

        self.assertEqual(
            report["status"],
            "execution_plan_ready",
        )
        self.assertEqual(report["framework"], "unittest")
        self.assertIn(
            str(self.python_executable.resolve()),
            report["arguments"],
        )
        self.assertIn("unittest", report["arguments"])
        self.assertTrue(report["generated"])
        self.assertFalse(report["executed"])

    def test_prepare_pytest_plan_when_installed(self):
        self.create_pytest_metadata()
        self.create_pytest_file()

        report = prepare_test_execution(
            self.project_path,
            test_path="tests/test_pytest.py",
        )

        self.assertEqual(
            report["status"],
            "execution_plan_ready",
        )
        self.assertEqual(report["framework"], "pytest")
        self.assertIn("pytest", report["arguments"])

    def test_pytest_execution_blocked_when_not_installed(self):
        self.create_pytest_file()

        report = prepare_test_execution(
            self.project_path,
            test_path="tests/test_pytest.py",
        )

        self.assertEqual(
            report["status"],
            "framework_not_installed",
        )
        self.assertFalse(report["executed"])

    def test_invalid_timeout_is_rejected(self):
        report = prepare_test_execution(
            self.project_path,
            timeout=5000,
        )

        self.assertEqual(report["status"], "invalid_timeout")

    def test_missing_project_is_rejected(self):
        missing_project = self.project_path / "missing"

        report = prepare_test_execution(missing_project)

        self.assertEqual(report["status"], "invalid_project")

    def test_execution_requires_explicit_approval(self):
        plan = prepare_test_execution(self.project_path)

        with patch(
            "projectpilot.test_executor.subprocess.run"
        ) as mock_run:
            report = execute_tests(plan)

        self.assertEqual(report["status"], "approval_required")
        self.assertFalse(report["executed"])
        mock_run.assert_not_called()

    def test_execution_runs_only_after_approval(self):
        plan = prepare_test_execution(self.project_path)

        completed = Mock()
        completed.stdout = "Ran 1 test\nOK"
        completed.stderr = ""
        completed.returncode = 0

        with patch(
            "projectpilot.test_executor.subprocess.run",
            return_value=completed,
        ) as mock_run:
            report = execute_tests(
                plan,
                approved=True,
            )

        self.assertEqual(report["status"], "tests_passed")
        self.assertTrue(report["executed"])
        self.assertEqual(report["return_code"], 0)

        call_kwargs = mock_run.call_args.kwargs

        self.assertFalse(call_kwargs["shell"])
        self.assertEqual(
            call_kwargs["cwd"],
            str(self.project_path.resolve()),
        )

    def test_modified_arguments_are_rejected(self):
        plan = prepare_test_execution(self.project_path)

        plan["arguments"] = [
            "python",
            "-c",
            "print('unexpected command')",
        ]

        with patch(
            "projectpilot.test_executor.subprocess.run"
        ) as mock_run:
            report = execute_tests(
                plan,
                approved=True,
            )

        self.assertEqual(report["status"], "plan_modified")
        self.assertFalse(report["executed"])
        mock_run.assert_not_called()

    def test_failed_test_process_is_reported(self):
        plan = prepare_test_execution(self.project_path)

        completed = Mock()
        completed.stdout = "FAILED"
        completed.stderr = "AssertionError"
        completed.returncode = 1

        with patch(
            "projectpilot.test_executor.subprocess.run",
            return_value=completed,
        ):
            report = execute_tests(
                plan,
                approved=True,
            )

        self.assertEqual(report["status"], "tests_failed")
        self.assertTrue(report["executed"])
        self.assertEqual(report["return_code"], 1)

    def test_timeout_is_reported(self):
        plan = prepare_test_execution(self.project_path)

        with patch(
            "projectpilot.test_executor.subprocess.run",
            side_effect=subprocess.TimeoutExpired(
                cmd=plan["arguments"],
                timeout=plan["timeout"],
                output="partial output",
                stderr="",
            ),
        ):
            report = execute_tests(
                plan,
                approved=True,
            )

        self.assertEqual(report["status"], "execution_timeout")
        self.assertTrue(report["timed_out"])
        self.assertTrue(report["executed"])

    def test_execution_error_is_reported(self):
        plan = prepare_test_execution(self.project_path)

        with patch(
            "projectpilot.test_executor.subprocess.run",
            side_effect=OSError("Interpreter unavailable"),
        ):
            report = execute_tests(
                plan,
                approved=True,
            )

        self.assertEqual(report["status"], "execution_error")
        self.assertFalse(report["executed"])


if __name__ == "__main__":
    unittest.main()