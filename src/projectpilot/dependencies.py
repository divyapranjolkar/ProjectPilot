
import importlib.metadata
import os
import re

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

from pathlib import Path

from packaging.markers import default_environment
from packaging.requirements import InvalidRequirement, Requirement


EXCLUDED_DIRS = {
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".git",
    ".idea",
    ".vscode",
    "node_modules",
    "build",
    "dist",
    ".pytest_cache",
    ".mypy_cache",
}

PREFERRED_ENV_NAMES = [".venv", "venv", "env"]


def normalize_package_name(name):
    """Normalize a Python distribution name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_requirement_line(line, marker_environment=None):
    """
    Extract a package name from a requirement line.

    PEP 508 environment markers are evaluated against the current
    environment or an explicitly supplied marker environment.

    Requirements whose markers do not apply are ignored.
    """

    line = line.strip()

    if not line or line.startswith("#"):
        return None

    if line.startswith("-") or line.startswith("."):
        return None

    try:
        requirement = Requirement(line)
    except InvalidRequirement:
        # Preserve support for simple package-name extraction where
        # the line is not a valid PEP 508 requirement.
        match = re.match(
            r"^([A-Za-z0-9][A-Za-z0-9._-]*)",
            line,
        )

        if not match:
            return None

        return normalize_package_name(match.group(1))

    if requirement.marker is not None:
        environment = (
            marker_environment
            if marker_environment is not None
            else default_environment()
        )

        if not requirement.marker.evaluate(environment):
            return None

    return normalize_package_name(requirement.name)


def read_requirements_file(file_path, marker_environment=None):
    """Read applicable declared packages from requirements.txt."""

    packages = []

    try:
        with Path(file_path).open(
            "r",
            encoding="utf-8-sig",
        ) as file:
            for line in file:
                package = parse_requirement_line(
                    line,
                    marker_environment=marker_environment,
                )

                if package:
                    packages.append(package)

    except (OSError, UnicodeError) as error:
        raise ValueError(
            f"Could not read {file_path}: {error}"
        ) from error

    return packages


def read_pyproject_file(file_path, marker_environment=None):
    """
    Read applicable PEP 621 runtime dependencies from pyproject.toml.

    Only [project].dependencies are checked by default.

    Optional dependency groups are deliberately excluded because
    they are not necessarily installed in the target environment.
    """

    packages = []

    try:
        with Path(file_path).open("rb") as file:
            data = tomllib.load(file)

    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ValueError(
            f"Could not read {file_path}: {error}"
        ) from error

    project = data.get("project", {})

    if not isinstance(project, dict):
        return packages

    dependencies = project.get("dependencies", [])

    if not isinstance(dependencies, list):
        return packages

    for requirement in dependencies:
        if not isinstance(requirement, str):
            continue

        package = parse_requirement_line(
            requirement,
            marker_environment=marker_environment,
        )

        if package:
            packages.append(package)

    return packages


def find_dependency_files(project_path):
    """Find supported dependency files without entering excluded folders."""

    root = Path(project_path).expanduser().resolve()
    found_files = []

    if not root.exists() or not root.is_dir():
        return found_files

    def handle_walk_error(error):
        pass

    for current_root, directory_names, file_names in os.walk(
        root,
        topdown=True,
        onerror=handle_walk_error,
    ):
        current_path = Path(current_root)

        directory_names[:] = [
            name
            for name in directory_names
            if name not in EXCLUDED_DIRS
            and not (current_path / name / "pyvenv.cfg").is_file()
        ]

        for file_name in file_names:
            if file_name in {"requirements.txt", "pyproject.toml"}:
                file_path = current_path / file_name
                found_files.append(
                    str(file_path.relative_to(root))
                )

    return sorted(found_files)


def find_project_environments(project_path):
    """
    Find virtual environments inside a project.

    A directory is considered a virtual environment when it contains
    pyvenv.cfg. Its contents are not scanned.
    """

    root = Path(project_path).expanduser().resolve()
    environments = []

    if not root.exists() or not root.is_dir():
        return environments

    def handle_walk_error(error):
        pass

    for current_root, directory_names, file_names in os.walk(
        root,
        topdown=True,
        onerror=handle_walk_error,
    ):
        current_path = Path(current_root)

        if current_path == root and "pyvenv.cfg" in file_names:
            environments.append(".")
            directory_names.clear()
            continue

        for directory_name in list(directory_names):
            directory_path = current_path / directory_name

            if (directory_path / "pyvenv.cfg").is_file():
                environments.append(
                    str(directory_path.relative_to(root))
                )

        directory_names[:] = [
            name
            for name in directory_names
            if name not in EXCLUDED_DIRS
            and not (current_path / name / "pyvenv.cfg").is_file()
        ]

    return sorted(set(environments))


def select_project_environment(environments):
    """
    Select a project environment only when selection is unambiguous.
    """

    if not environments:
        return None

    if len(environments) == 1:
        return environments[0]

    for preferred_name in PREFERRED_ENV_NAMES:
        matches = [
            environment
            for environment in environments
            if Path(environment).name.lower() == preferred_name
        ]

        if len(matches) == 1:
            return matches[0]

    return None


def find_site_packages(environment_path):
    """
    Locate site-packages inside a virtual environment.

    Supports common Windows and Unix Python environment layouts.
    """

    environment_path = Path(environment_path)

    candidates = [
        environment_path / "Lib" / "site-packages",
    ]

    for pattern in (
        "lib/python*/site-packages",
        "lib64/python*/site-packages",
    ):
        candidates.extend(environment_path.glob(pattern))

    existing = [
        candidate.resolve()
        for candidate in candidates
        if candidate.is_dir()
    ]

    if len(existing) == 1:
        return existing[0]

    if len(existing) > 1:
        return None

    return None


def get_installed_distribution_names(site_packages_path):
    """
    Read installed distribution metadata from a specific site-packages
    directory. This does not import or execute installed packages.
    """

    site_packages_path = Path(site_packages_path)

    if not site_packages_path.is_dir():
        return set()

    installed = set()

    try:
        distributions = importlib.metadata.distributions(
            path=[str(site_packages_path)]
        )

        for distribution in distributions:
            name = distribution.metadata.get("Name")

            if name:
                installed.add(normalize_package_name(name))

    except (OSError, ValueError) as error:
        raise ValueError(
            f"Could not inspect {site_packages_path}: {error}"
        ) from error

    return installed


def inspect_dependencies(project_path):
    """
    Compare applicable declared project dependencies with installed
    package metadata in the target project's virtual environment.

    This function is read-only. It never installs or changes packages.
    """

    root = Path(project_path).expanduser().resolve()

    report = {
        "project_path": str(root),
        "project_exists": root.exists() and root.is_dir(),
        "checked_python_executable": None,
        "checked_site_packages": None,
        "target_environment": None,
        "project_environments": [],
        "dependency_files": [],
        "declared_dependencies": [],
        "installed_dependencies": [],
        "missing_dependencies": [],
        "unsupported_files": [],
        "errors": [],
        "status": "unknown",
    }

    if not report["project_exists"]:
        report["status"] = "invalid_project"
        report["errors"].append(
            "The specified project directory does not exist."
        )
        return report

    report["project_environments"] = find_project_environments(root)

    if not report["project_environments"]:
        report["status"] = "no_project_environment"
        report["errors"].append(
            "No virtual environment was found inside the target project."
        )
        return report

    selected_environment = select_project_environment(
        report["project_environments"]
    )

    if selected_environment is None:
        report["status"] = "ambiguous_project_environments"
        report["errors"].append(
            "Multiple virtual environments were found and none could "
            "be selected unambiguously."
        )
        return report

    environment_path = (
        root
        if selected_environment == "."
        else (root / selected_environment).resolve()
    )

    report["target_environment"] = selected_environment

    if os.name == "nt":
        interpreter_path = environment_path / "Scripts" / "python.exe"
    else:
        interpreter_path = environment_path / "bin" / "python"

    report["checked_python_executable"] = str(interpreter_path)

    site_packages = find_site_packages(environment_path)

    if site_packages is None:
        report["status"] = "site_packages_not_found"
        report["errors"].append(
            "Could not uniquely locate site-packages in the "
            "target virtual environment."
        )
        return report

    report["checked_site_packages"] = str(site_packages)

    try:
        installed = get_installed_distribution_names(site_packages)
    except ValueError as error:
        report["status"] = "inspection_errors"
        report["errors"].append(str(error))
        return report

    report["dependency_files"] = find_dependency_files(root)

    declared = set()

    for relative_file in report["dependency_files"]:
        file_path = root / relative_file

        try:
            if file_path.name == "requirements.txt":
                packages = read_requirements_file(file_path)

            elif file_path.name == "pyproject.toml":
                packages = read_pyproject_file(file_path)

            else:
                report["unsupported_files"].append(relative_file)
                continue

            declared.update(packages)

        except ValueError as error:
            report["errors"].append(str(error))

    report["declared_dependencies"] = sorted(declared)

    report["installed_dependencies"] = sorted(
        declared.intersection(installed)
    )

    report["missing_dependencies"] = sorted(
        declared.difference(installed)
    )

    if report["errors"]:
        report["status"] = "inspection_errors"
    elif not report["dependency_files"]:
        report["status"] = "no_dependency_files"
    elif not declared:
        report["status"] = "no_declared_dependencies"
    elif report["missing_dependencies"]:
        report["status"] = "missing_dependencies"
    else:
        report["status"] = "all_dependencies_installed"

    return report


def print_dependency_report(report):
    """Print a readable dependency inspection report."""

    print("\n" + "=" * 60)
    print("               DEPENDENCY INSPECTION")
    print("=" * 60)

    print(f"\nProject path: {report['project_path']}")
    print(
        f"Project exists: "
        f"{'Yes' if report['project_exists'] else 'No'}"
    )

    print("\nTARGET ENVIRONMENT")
    print("-" * 60)
    print(f"Environment: {report['target_environment'] or 'Not selected'}")
    print(
        "Python executable: "
        f"{report['checked_python_executable'] or 'Not checked'}"
    )
    print(
        "Site-packages: "
        f"{report['checked_site_packages'] or 'Not found'}"
    )

    if report["project_environments"]:
        print("\nPROJECT ENVIRONMENTS")
        print("-" * 60)

        for environment in report["project_environments"]:
            print(f"  {environment}")

    print("\nDEPENDENCY FILES")
    print("-" * 60)

    if report["dependency_files"]:
        for file in report["dependency_files"]:
            print(f"  {file}")
    else:
        print("  No supported dependency files found.")

    print("\nDECLARED DEPENDENCIES")
    print("-" * 60)

    if report["declared_dependencies"]:
        for package in report["declared_dependencies"]:
            print(f"  {package}")
    else:
        print("  No dependencies declared.")

    print("\nINSTALLED DECLARED DEPENDENCIES")
    print("-" * 60)

    if report["installed_dependencies"]:
        for package in report["installed_dependencies"]:
            print(f"  {package}")
    else:
        print("  No declared dependencies found installed.")

    print("\nMISSING DEPENDENCIES")
    print("-" * 60)

    if report["missing_dependencies"]:
        for package in report["missing_dependencies"]:
            print(f"  {package}")
    else:
        print("  No missing declared dependencies.")

    print("\nDEPENDENCY STATUS")
    print("-" * 60)
    print(f"Status: {report['status']}")

    if report["errors"]:
        print("\nINSPECTION ERRORS")
        print("-" * 60)

        for error in report["errors"]:
            print(f"  {error}")

    print("\n" + "=" * 60)
    print("             INSPECTION COMPLETED")
    print("=" * 60)
