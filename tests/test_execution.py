
import tempfile
import unittest
from pathlib import Path

from projectpilot.execution import (
    detect_application_type,
    discover_entry_points,
    find_project_interpreters,
    generate_launch_command,
    print_execution_report,
)


class TestExecutionManager(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_file(self, relative_path, content="print('test')\n"):
        file_path = self.project_path / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def create_environment(self, name=".venv"):
        environment = self.project_path / name
        environment.mkdir(parents=True, exist_ok=True)

        (environment / "pyvenv.cfg").write_text(
            "version = 3.12.0\n",
            encoding="utf-8",
        )

        if __import__("os").name == "nt":
            executable = environment / "Scripts" / "python.exe"
        else:
            executable = environment / "bin" / "python"

        executable.parent.mkdir(parents=True, exist_ok=True)
        executable.write_text("test interpreter", encoding="utf-8")

        return executable

    def test_detect_streamlit(self):
        file_path = self.create_file(
            "app.py",
            "import streamlit as st\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(result["application_type"], "streamlit")
        self.assertEqual(result["detected_frameworks"], ["streamlit"])

    def test_detect_flask(self):
        file_path = self.create_file(
            "app.py",
            "from flask import Flask\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(result["application_type"], "flask")

    def test_detect_fastapi(self):
        file_path = self.create_file(
            "main.py",
            "from fastapi import FastAPI\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(result["application_type"], "fastapi")

    def test_detect_django(self):
        file_path = self.create_file(
            "manage.py",
            "import django\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(result["application_type"], "django")

    def test_detect_standard_python(self):
        file_path = self.create_file(
            "main.py",
            "print('Hello World')\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(
            result["application_type"],
            "standard_python",
        )
        self.assertEqual(result["detected_frameworks"], [])

    def test_ignore_framework_names_in_comments(self):
        file_path = self.create_file(
            "app.py",
            "# import streamlit\nprint('Hello')\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(
            result["application_type"],
            "standard_python",
        )

    def test_detect_multiple_frameworks(self):
        file_path = self.create_file(
            "app.py",
            "import streamlit\nfrom fastapi import FastAPI\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(
            result["application_type"],
            "multiple_frameworks",
        )
        self.assertEqual(
            result["detected_frameworks"],
            ["fastapi", "streamlit"],
        )

    def test_invalid_python_source(self):
        file_path = self.create_file(
            "app.py",
            "def broken(\n",
        )

        result = detect_application_type(file_path)

        self.assertEqual(result["application_type"], "unknown")
        self.assertIsNotNone(result["detection_error"])

    def test_detect_app_py(self):
        self.create_file("app.py")

        report = discover_entry_points(self.project_path)

        self.assertEqual(report["status"], "entry_points_found")
        self.assertEqual(len(report["entry_points"]), 1)
        self.assertEqual(report["entry_points"][0]["name"], "app.py")
        self.assertEqual(
            report["entry_points"][0]["type"],
            "application",
        )

    def test_detect_multiple_entry_points(self):
        self.create_file("app.py")
        self.create_file("main.py")
        self.create_file("run.py")

        report = discover_entry_points(self.project_path)

        names = [
            entry["name"]
            for entry in report["entry_points"]
        ]

        self.assertEqual(names, ["app.py", "main.py", "run.py"])

    def test_detect_nested_entry_point(self):
        self.create_file("src/app.py")

        report = discover_entry_points(self.project_path)

        self.assertEqual(len(report["entry_points"]), 1)
        self.assertEqual(
            report["entry_points"][0]["relative_path"],
            str(Path("src") / "app.py"),
        )

    def test_ignore_virtual_environment(self):
        environment = self.project_path / ".venv"
        environment.mkdir()

        (environment / "pyvenv.cfg").write_text(
            "version = 3.12.0\n",
            encoding="utf-8",
        )

        self.create_file(".venv/app.py")

        report = discover_entry_points(self.project_path)

        self.assertEqual(report["entry_points"], [])
        self.assertEqual(report["status"], "no_entry_points_found")

    def test_ignore_unrecognized_python_files(self):
        self.create_file("helper.py")
        self.create_file("utilities.py")

        report = discover_entry_points(self.project_path)

        self.assertEqual(report["entry_points"], [])
        self.assertEqual(report["status"], "no_entry_points_found")

    def test_nonexistent_project(self):
        missing_path = self.project_path / "missing"

        report = discover_entry_points(missing_path)

        self.assertFalse(report["project_exists"])
        self.assertEqual(report["status"], "invalid_project")

    def test_no_entry_points(self):
        self.create_file("helper.py")

        report = discover_entry_points(self.project_path)

        self.assertEqual(report["status"], "no_entry_points_found")

    def test_print_execution_report(self):
        self.create_file("app.py", "import streamlit\n")

        report = discover_entry_points(self.project_path)

        print_execution_report(report)

    # Environment and command-generation tests

    def test_find_project_interpreter(self):
        executable = self.create_environment()

        report = find_project_interpreters(self.project_path)

        self.assertEqual(report["status"], "interpreter_found")
        self.assertEqual(
            report["interpreters"],
            [str(executable)],
        )

    def test_no_project_interpreter(self):
        report = find_project_interpreters(self.project_path)

        self.assertEqual(
            report["status"],
            "no_project_environment",
        )
        self.assertEqual(report["interpreters"], [])

    def test_ambiguous_project_interpreters(self):
        self.create_environment(".venv")
        self.create_environment("venv")

        report = find_project_interpreters(self.project_path)

        self.assertEqual(
            report["status"],
            "ambiguous_environments",
        )
        self.assertEqual(len(report["interpreters"]), 2)

    def test_generate_streamlit_command(self):
        executable = self.create_environment()

        app_file = self.create_file(
            "app.py",
            "import streamlit\n",
        )

        entry_point = {
            "path": str(app_file),
            "application_type": "streamlit",
        }

        result = generate_launch_command(
            self.project_path,
            entry_point,
        )

        self.assertEqual(result["status"], "command_generated")
        self.assertEqual(result["python_executable"], str(executable))
        self.assertIn("-m", result["arguments"])
        self.assertIn("streamlit", result["arguments"])
        self.assertIn("run", result["arguments"])
        self.assertIn(str(app_file.resolve()), result["arguments"])
        self.assertFalse(result["executed"])

    def test_generate_standard_python_command(self):
        executable = self.create_environment()

        main_file = self.create_file("main.py")

        entry_point = {
            "path": str(main_file),
            "application_type": "standard_python",
        }

        result = generate_launch_command(
            self.project_path,
            entry_point,
        )

        self.assertEqual(result["status"], "command_generated")
        self.assertEqual(result["python_executable"], str(executable))
        self.assertEqual(
            result["arguments"],
            [str(executable), str(main_file.resolve())],
        )
        self.assertFalse(result["executed"])

    def test_command_generation_without_environment(self):
        app_file = self.create_file("app.py")

        entry_point = {
            "path": str(app_file),
            "application_type": "streamlit",
        }

        result = generate_launch_command(
            self.project_path,
            entry_point,
        )

        self.assertEqual(
            result["status"],
            "no_project_environment",
        )
        self.assertIsNone(result["command"])

    def test_command_generation_with_unsupported_framework(self):
        self.create_environment()

        app_file = self.create_file("app.py")

        entry_point = {
            "path": str(app_file),
            "application_type": "fastapi",
        }

        result = generate_launch_command(
            self.project_path,
            entry_point,
        )

        self.assertEqual(
            result["status"],
            "manual_configuration_required",
        )
        self.assertIsNone(result["command"])

    def test_reject_entry_point_outside_project(self):
        self.create_environment()

        outside_dir = self.project_path.parent / (
            self.project_path.name + "_outside"
        )
        outside_dir.mkdir()

        outside_file = outside_dir / "app.py"
        outside_file.write_text(
            "import streamlit\n",
            encoding="utf-8",
        )

        try:
            result = generate_launch_command(
                self.project_path,
                {
                    "path": str(outside_file),
                    "application_type": "streamlit",
                },
            )

            self.assertEqual(
                result["status"],
                "entry_point_outside_project",
            )
        finally:
            outside_file.unlink()
            outside_dir.rmdir()

    def test_reject_invalid_entry_point(self):
        result = generate_launch_command(
            self.project_path,
            None,
        )

        self.assertEqual(result["status"], "invalid_entry_point")


if __name__ == "__main__":
    unittest.main()
