
import tempfile
import unittest
from pathlib import Path

from projectpilot.inspector import inspect_project, print_report


class TestProjectInspector(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_inspect_existing_project(self):
        report = inspect_project(self.project_path)

        self.assertTrue(report["exists"])

    def test_detect_python_files(self):
        python_file = self.project_path / "main.py"
        python_file.write_text(
            "print('Hello World')",
            encoding="utf-8",
        )

        report = inspect_project(self.project_path)

        self.assertIn("main.py", report["python_files"])

    def test_detect_dependency_files(self):
        dependency_file = self.project_path / "requirements.txt"
        dependency_file.write_text(
            "requests",
            encoding="utf-8",
        )

        report = inspect_project(self.project_path)

        self.assertIn(
            "requirements.txt",
            report["dependency_files"],
        )

    def test_detect_virtual_environment(self):
        environment = self.project_path / ".venv"
        environment.mkdir()

        (environment / "pyvenv.cfg").write_text(
            "home = Python",
            encoding="utf-8",
        )

        report = inspect_project(self.project_path)

        self.assertIn(
            ".venv",
            report["virtual_environments"],
        )

    def test_ignore_venv_python_files(self):
        environment = self.project_path / ".venv"
        environment.mkdir()

        (environment / "pyvenv.cfg").write_text(
            "home = Python",
            encoding="utf-8",
        )

        python_file = environment / "internal.py"
        python_file.write_text(
            "print('ignored')",
            encoding="utf-8",
        )

        report = inspect_project(self.project_path)

        self.assertNotIn(
            ".venv/internal.py",
            report["python_files"],
        )

    def test_nonexistent_project(self):
        missing_path = self.project_path / "does_not_exist"

        report = inspect_project(missing_path)

        self.assertFalse(report["exists"])
        self.assertTrue(report["errors"])

    def test_print_report(self):
        report = inspect_project(self.project_path)

        print_report(report)


if __name__ == "__main__":
    unittest.main()
