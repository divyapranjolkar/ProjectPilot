
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from projectpilot.environment import (
    find_project_environments,
    inspect_environment,
    print_environment_report,
)


class TestEnvironmentInspector(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_fake_environment(self, name=".venv"):
        environment = self.project_path / name
        environment.mkdir(parents=True)

        (environment / "pyvenv.cfg").write_text(
            "home = Python",
            encoding="utf-8",
        )

        scripts = environment / "Scripts"
        scripts.mkdir()

        (scripts / "internal.py").write_text(
            "print('environment file')",
            encoding="utf-8",
        )

        return environment

    def test_find_project_environment(self):
        self.create_fake_environment()

        environments = find_project_environments(self.project_path)

        self.assertIn(".venv", environments)

    def test_environment_contents_are_not_scanned(self):
        self.create_fake_environment()

        environments = find_project_environments(self.project_path)

        self.assertEqual(environments, [".venv"])

    def test_inspect_existing_project(self):
        report = inspect_environment(self.project_path)

        self.assertTrue(report["project_exists"])

    def test_detect_python_runtime(self):
        report = inspect_environment(self.project_path)

        self.assertTrue(report["python_version"])
        self.assertTrue(report["python_executable"])
        self.assertTrue(report["python_prefix"])

    def test_detect_active_project_environment(self):
        environment = self.create_fake_environment()

        with (
            patch("projectpilot.environment.sys.prefix", str(environment)),
            patch(
                "projectpilot.environment.sys.base_prefix",
                str(self.project_path / "base_python"),
            ),
        ):
            report = inspect_environment(self.project_path)

        self.assertTrue(
            report["active_environment_belongs_to_project"]
        )
        self.assertEqual(report["active_environment"], ".venv")
        self.assertEqual(report["status"], "project_environment_active")

    def test_detect_different_environment(self):
        self.create_fake_environment()

        with (
            patch(
                "projectpilot.environment.sys.prefix",
                str(self.project_path / "another_environment"),
            ),
            patch(
                "projectpilot.environment.sys.base_prefix",
                str(self.project_path / "base_python"),
            ),
        ):
            report = inspect_environment(self.project_path)

        self.assertFalse(
            report["active_environment_belongs_to_project"]
        )
        self.assertEqual(
            report["status"],
            "different_environment_active",
        )

    def test_no_project_environment(self):
        report = inspect_environment(self.project_path)

        self.assertEqual(
            report["status"],
            "no_project_environment",
        )

    def test_nonexistent_project(self):
        missing_path = self.project_path / "missing"

        report = inspect_environment(missing_path)

        self.assertFalse(report["project_exists"])
        self.assertEqual(report["status"], "invalid_project")
        self.assertTrue(report["errors"])

    def test_print_environment_report(self):
        report = inspect_environment(self.project_path)

        # Should print without raising an exception.
        print_environment_report(report)


if __name__ == "__main__":
    unittest.main()
