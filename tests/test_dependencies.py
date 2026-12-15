
import tempfile
import unittest
from pathlib import Path

from projectpilot.dependencies import (
    find_dependency_files,
    find_project_environments,
    find_site_packages,
    get_installed_distribution_names,
    inspect_dependencies,
    normalize_package_name,
    parse_requirement_line,
    print_dependency_report,
    read_pyproject_file,
    read_requirements_file,
    select_project_environment,
)


class TestDependencyInspector(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_environment(self, name=".venv"):
        environment = self.project_path / name
        environment.mkdir(parents=True)

        (environment / "pyvenv.cfg").write_text(
            "home = Python\nversion = 3.12.0\n",
            encoding="utf-8",
        )

        if __import__("os").name == "nt":
            site_packages = environment / "Lib" / "site-packages"
        else:
            site_packages = (
                environment / "lib" / "python3.12" / "site-packages"
            )

        site_packages.mkdir(parents=True)

        return environment, site_packages

    def create_distribution(self, site_packages, package_name):
        distribution = (
            site_packages / f"{package_name}-1.0.dist-info"
        )
        distribution.mkdir()

        (distribution / "METADATA").write_text(
            "Metadata-Version: 2.1\n"
            f"Name: {package_name}\n"
            "Version: 1.0\n",
            encoding="utf-8",
        )

    def test_normalize_package_name(self):
        self.assertEqual(
            normalize_package_name("My_Package.Name"),
            "my-package-name",
        )

    def test_parse_requirement_line(self):
        self.assertEqual(
            parse_requirement_line("requests>=2.31"),
            "requests",
        )

    def test_parse_requirement_with_extras(self):
        self.assertEqual(
            parse_requirement_line("requests[security]>=2.31"),
            "requests",
        )

    def test_skip_comments_and_options(self):
        self.assertIsNone(parse_requirement_line("# comment"))
        self.assertIsNone(parse_requirement_line("-r other.txt"))

    def test_marker_excludes_dependency(self):
        environment = {
            "python_version": "3.12",
            "python_full_version": "3.12.0",
            "os_name": "nt",
            "sys_platform": "win32",
            "platform_system": "Windows",
            "platform_release": "",
            "platform_version": "",
            "platform_machine": "AMD64",
            "platform_python_implementation": "CPython",
            "implementation_name": "cpython",
            "implementation_version": "3.12.0",
            "extra": "",
        }

        self.assertIsNone(
            parse_requirement_line(
                'tomli>=2.0.1; python_version < "3.11"',
                marker_environment=environment,
            )
        )

    def test_marker_includes_dependency(self):
        environment = {
            "python_version": "3.10",
            "python_full_version": "3.10.0",
            "os_name": "nt",
            "sys_platform": "win32",
            "platform_system": "Windows",
            "platform_release": "",
            "platform_version": "",
            "platform_machine": "AMD64",
            "platform_python_implementation": "CPython",
            "implementation_name": "cpython",
            "implementation_version": "3.10.0",
            "extra": "",
        }

        self.assertEqual(
            parse_requirement_line(
                'tomli>=2.0.1; python_version < "3.11"',
                marker_environment=environment,
            ),
            "tomli",
        )

    def test_read_requirements_file(self):
        requirements = self.project_path / "requirements.txt"

        requirements.write_text(
            "requests>=2.31\nrich\n# comment\n",
            encoding="utf-8",
        )

        packages = read_requirements_file(requirements)

        self.assertEqual(
            sorted(packages),
            ["requests", "rich"],
        )

    def test_read_pyproject_file(self):
        pyproject = self.project_path / "pyproject.toml"

        pyproject.write_text(
            '[project]\n'
            'name = "sample-project"\n'
            'dependencies = ["requests>=2.31", "rich"]\n'
            '\n'
            '[project.optional-dependencies]\n'
            'test = ["pytest"]\n',
            encoding="utf-8",
        )

        packages = read_pyproject_file(pyproject)

        self.assertEqual(
            sorted(packages),
            ["requests", "rich"],
        )

    def test_pyproject_marker_excludes_dependency(self):
        pyproject = self.project_path / "pyproject.toml"

        pyproject.write_text(
            '[project]\n'
            'name = "sample-project"\n'
            'dependencies = [\n'
            '    "tomli>=2.0.1; python_version < \'3.11\'"\n'
            ']\n',
            encoding="utf-8",
        )

        environment = {
            "python_version": "3.12",
            "python_full_version": "3.12.0",
            "os_name": "nt",
            "sys_platform": "win32",
            "platform_system": "Windows",
            "platform_release": "",
            "platform_version": "",
            "platform_machine": "AMD64",
            "platform_python_implementation": "CPython",
            "implementation_name": "cpython",
            "implementation_version": "3.12.0",
            "extra": "",
        }

        packages = read_pyproject_file(
            pyproject,
            marker_environment=environment,
        )

        self.assertEqual(packages, [])

    def test_pyproject_marker_includes_dependency(self):
        pyproject = self.project_path / "pyproject.toml"

        pyproject.write_text(
            '[project]\n'
            'name = "sample-project"\n'
            'dependencies = [\n'
            '    "tomli>=2.0.1; python_version < \'3.11\'"\n'
            ']\n',
            encoding="utf-8",
        )

        environment = {
            "python_version": "3.10",
            "python_full_version": "3.10.0",
            "os_name": "nt",
            "sys_platform": "win32",
            "platform_system": "Windows",
            "platform_release": "",
            "platform_version": "",
            "platform_machine": "AMD64",
            "platform_python_implementation": "CPython",
            "implementation_name": "cpython",
            "implementation_version": "3.10.0",
            "extra": "",
        }

        packages = read_pyproject_file(
            pyproject,
            marker_environment=environment,
        )

        self.assertEqual(packages, ["tomli"])

    def test_find_dependency_files(self):
        (self.project_path / "requirements.txt").write_text(
            "requests",
            encoding="utf-8",
        )

        (self.project_path / "pyproject.toml").write_text(
            '[project]\nname = "sample"\n',
            encoding="utf-8",
        )

        files = find_dependency_files(self.project_path)

        self.assertIn("requirements.txt", files)
        self.assertIn("pyproject.toml", files)

    def test_ignore_virtual_environment(self):
        environment, _ = self.create_environment()

        (environment / "requirements.txt").write_text(
            "should-not-be-found",
            encoding="utf-8",
        )

        files = find_dependency_files(self.project_path)

        self.assertEqual(files, [])

    def test_find_project_environment(self):
        self.create_environment()

        environments = find_project_environments(self.project_path)

        self.assertEqual(environments, [".venv"])

    def test_select_single_environment(self):
        selected = select_project_environment([".venv"])

        self.assertEqual(selected, ".venv")

    def test_select_preferred_environment(self):
        selected = select_project_environment(
            ["custom_env", ".venv"]
        )

        self.assertEqual(selected, ".venv")

    def test_ambiguous_environments(self):
        selected = select_project_environment(
            ["environment_a", "environment_b"]
        )

        self.assertIsNone(selected)

    def test_find_site_packages(self):
        environment, expected_site_packages = self.create_environment()

        actual = find_site_packages(environment)

        self.assertEqual(actual, expected_site_packages.resolve())

    def test_read_installed_distribution_metadata(self):
        _, site_packages = self.create_environment()
        self.create_distribution(site_packages, "requests")

        installed = get_installed_distribution_names(site_packages)

        self.assertIn("requests", installed)

    def test_detect_missing_dependency_in_target_environment(self):
        self.create_environment()

        (self.project_path / "requirements.txt").write_text(
            "requests\n",
            encoding="utf-8",
        )

        report = inspect_dependencies(self.project_path)

        self.assertEqual(
            report["missing_dependencies"],
            ["requests"],
        )
        self.assertEqual(
            report["status"],
            "missing_dependencies",
        )

    def test_detect_installed_dependency_in_target_environment(self):
        _, site_packages = self.create_environment()
        self.create_distribution(site_packages, "requests")

        (self.project_path / "requirements.txt").write_text(
            "requests\n",
            encoding="utf-8",
        )

        report = inspect_dependencies(self.project_path)

        self.assertEqual(
            report["installed_dependencies"],
            ["requests"],
        )
        self.assertEqual(
            report["missing_dependencies"],
            [],
        )
        self.assertEqual(
            report["status"],
            "all_dependencies_installed",
        )

    def test_no_project_environment(self):
        report = inspect_dependencies(self.project_path)

        self.assertEqual(
            report["status"],
            "no_project_environment",
        )

    def test_multiple_ambiguous_environments(self):
        self.create_environment("environment_a")
        self.create_environment("environment_b")

        report = inspect_dependencies(self.project_path)

        self.assertEqual(
            report["status"],
            "ambiguous_project_environments",
        )

    def test_nonexistent_project(self):
        missing = self.project_path / "missing"

        report = inspect_dependencies(missing)

        self.assertFalse(report["project_exists"])
        self.assertEqual(report["status"], "invalid_project")

    def test_print_dependency_report(self):
        self.create_environment()

        (self.project_path / "requirements.txt").write_text(
            "requests\n",
            encoding="utf-8",
        )

        report = inspect_dependencies(self.project_path)

        print_dependency_report(report)


if __name__ == "__main__":
    unittest.main()
