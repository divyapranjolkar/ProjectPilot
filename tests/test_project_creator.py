
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from projectpilot.project_creator import create_project


class TestProjectCreator(unittest.TestCase):

    def test_create_project_without_venv(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir) / "demo_project"

            result = create_project(
                project_path,
                create_venv=False,
            )

            self.assertEqual(result["status"], "success")
            self.assertFalse(
                result["virtual_environment_created"]
            )

            self.assertTrue((project_path / "main.py").exists())
            self.assertTrue((project_path / "README.md").exists())
            self.assertTrue((project_path / "pyproject.toml").exists())
            self.assertTrue((project_path / ".gitignore").exists())
            self.assertTrue(
                (project_path / "tests" / "test_main.py").exists()
            )

    @patch("projectpilot.project_creator.subprocess.run")
    def test_create_project_with_venv(self, mock_run):
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir) / "demo_project"

            result = create_project(
                project_path,
                create_venv=True,
            )

            self.assertEqual(result["status"], "success")
            self.assertTrue(
                result["virtual_environment_created"]
            )
            mock_run.assert_called_once()

            command = mock_run.call_args.args[0]

            self.assertEqual(command[1:3], ["-m", "venv"])

    def test_existing_directory_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir) / "existing_project"
            project_path.mkdir()

            existing_file = project_path / "important.txt"
            existing_file.write_text(
                "Keep this file.",
                encoding="utf-8",
            )

            with self.assertRaises(FileExistsError):
                create_project(
                    project_path,
                    create_venv=False,
                )

            self.assertTrue(existing_file.exists())
            self.assertEqual(
                existing_file.read_text(encoding="utf-8"),
                "Keep this file.",
            )

    @patch(
        "projectpilot.project_creator.subprocess.run",
        side_effect=__import__("subprocess").CalledProcessError(
            1,
            ["python", "-m", "venv"],
            stderr="Virtual environment creation failed",
        ),
    )
    def test_failed_venv_creation_cleans_up_project(self, mock_run):
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir) / "failed_project"

            with self.assertRaises(
                __import__("subprocess").CalledProcessError
            ):
                create_project(
                    project_path,
                    create_venv=True,
                )

            self.assertFalse(project_path.exists())
            mock_run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
