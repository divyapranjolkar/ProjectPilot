
import json
from pathlib import Path

from projectpilot.inspector import inspect_project
from projectpilot.environment import inspect_environment
from projectpilot.dependencies import inspect_dependencies
from projectpilot.execution import discover_entry_points
from projectpilot.test_manager import (
    discover_tests,
    detect_testing_frameworks,
)
from projectpilot.test_executor import inspect_test_environment
from projectpilot.diagnostics import diagnose_project


REPORT_SCHEMA_VERSION = "1.0"


def _collect_section(name, function, project_path, errors):
    try:
        result = function(str(project_path))

        if not isinstance(result, dict):
            raise TypeError(
                f"{name} did not return a dictionary."
            )

        return result

    except Exception as error:
        errors.append(
            {
                "section": name,
                "error_type": type(error).__name__,
                "message": str(error),
            }
        )

        return {
            "status": "section_failed",
            "error": str(error),
        }


def generate_project_report(project_path):
    """
    Collect information from ProjectPilot inspection modules.

    This function is read-only. It does not execute applications,
    execute tests, install dependencies, or modify project files.
    """

    root = Path(project_path).expanduser()

    if not root.exists() or not root.is_dir():
        return {
            "schema_version": REPORT_SCHEMA_VERSION,
            "project_path": str(root),
            "status": "report_failed",
            "sections": {},
            "diagnostics": {
                "status": "diagnostics_failed",
                "findings": [
                    {
                        "code": "PROJECT_NOT_FOUND",
                        "severity": "error",
                        "category": "project",
                        "message": (
                            "The specified project directory does not exist."
                        ),
                        "recommendation": (
                            "Check the project path and provide an existing "
                            "project directory."
                        ),
                    }
                ],
            },
            "collection_errors": [],
        }

    root = root.resolve()
    collection_errors = []

    section_functions = {
        "project": inspect_project,
        "environment": inspect_environment,
        "dependencies": inspect_dependencies,
        "entry_points": discover_entry_points,
        "tests": discover_tests,
        "test_framework": detect_testing_frameworks,
        "test_environment": inspect_test_environment,
    }

    sections = {}

    for name, function in section_functions.items():
        sections[name] = _collect_section(
            name,
            function,
            root,
            collection_errors,
        )

    try:
        diagnostics = diagnose_project(str(root))

        if not isinstance(diagnostics, dict):
            raise TypeError(
                "Diagnostic engine did not return a dictionary."
            )

    except Exception as error:
        collection_errors.append(
            {
                "section": "diagnostics",
                "error_type": type(error).__name__,
                "message": str(error),
            }
        )

        diagnostics = {
            "status": "diagnostics_failed",
            "findings": [],
        }

    status = (
        "report_completed"
        if not collection_errors
        else "report_completed_with_errors"
    )

    return {
        "schema_version": REPORT_SCHEMA_VERSION,
        "project_path": str(root),
        "status": status,
        "sections": sections,
        "diagnostics": diagnostics,
        "collection_errors": collection_errors,
    }


def render_json_report(report, indent=4):
    """Return the complete report as formatted JSON text."""

    if not isinstance(report, dict):
        raise TypeError("Report must be a dictionary.")

    if not isinstance(indent, int) or isinstance(indent, bool) or indent < 0:
        raise ValueError("Indent must be a non-negative integer.")

    return json.dumps(
        report,
        indent=indent,
        ensure_ascii=False,
        default=str,
    )


def _format_value(value):
    if value is None:
        return "None"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, list):
        if not value:
            return "None"

        return ", ".join(map(str, value))

    if isinstance(value, dict):
        return json.dumps(
            value,
            ensure_ascii=False,
            default=str,
        )

    return str(value)


def _markdown_section(title, data):
    lines = [
        f"## {title}",
        "",
    ]

    if not isinstance(data, dict):
        lines.append(_format_value(data))
        lines.append("")
        return lines

    for key, value in data.items():
        label = key.replace("_", " ").title()

        if isinstance(value, dict):
            lines.append(f"### {label}")
            lines.append("")
            lines.extend(
                _markdown_section(label, value)[2:]
            )

        elif isinstance(value, list):
            lines.append(f"**{label}:**")

            if not value:
                lines.append("- None")
            else:
                for item in value:
                    if isinstance(item, dict):
                        lines.append(
                            f"- `{json.dumps(item, ensure_ascii=False, default=str)}`"
                        )
                    else:
                        lines.append(f"- {_format_value(item)}")

            lines.append("")

        else:
            lines.append(
                f"- **{label}:** {_format_value(value)}"
            )

    lines.append("")
    return lines


def render_markdown_report(report):
    """Return a human-readable Markdown project report."""

    if not isinstance(report, dict):
        raise TypeError("Report must be a dictionary.")

    lines = [
        "# ProjectPilot Project Report",
        "",
        f"**Project:** {report.get('project_path', 'Unknown')}",
        f"**Status:** {report.get('status', 'Unknown')}",
        f"**Schema version:** {report.get('schema_version', 'Unknown')}",
        "",
    ]

    sections = report.get("sections", {})

    if isinstance(sections, dict):
        for name, data in sections.items():
            title = name.replace("_", " ").title()
            lines.extend(
                _markdown_section(title, data)
            )

    diagnostics = report.get("diagnostics")

    if diagnostics is not None:
        lines.extend(
            _markdown_section("Diagnostics", diagnostics)
        )

    collection_errors = report.get("collection_errors", [])

    lines.extend(
        _markdown_section(
            "Report Collection Errors",
            {"errors": collection_errors},
        )
    )

    lines.extend(
        [
            "---",
            "",
            "Generated by ProjectPilot.",
            "",
        ]
    )

    return "\n".join(lines)


def print_project_report(report):
    """Print a concise terminal summary of a project report."""

    if not isinstance(report, dict):
        print("Invalid project report.")
        return

    print("\n" + "=" * 65)
    print("                 PROJECTPILOT PROJECT REPORT")
    print("=" * 65)

    print(f"\nProject: {report.get('project_path', 'Unknown')}")
    print(f"Report status: {report.get('status', 'Unknown')}")

    sections = report.get("sections", {})

    print("\nPROJECT OVERVIEW")
    print("-" * 65)

    project = sections.get("project", {})

    if isinstance(project, dict):
        project_path = project.get("project_path", "Unknown")
        project_name = Path(project_path).name

        print(f"Project name: {project_name}")
        print(f"Project exists: {_format_value(project.get('exists'))}")
        print(f"Python files: {len(project.get('python_files', []))}")
        print(
            f"Dependency files: "
            f"{_format_value(project.get('dependency_files', []))}"
        )
        print(
            f"Virtual environments: "
            f"{_format_value(project.get('virtual_environments', []))}"
        )
        print(f"Project directories: {len(project.get('directories', []))}")

    for name, data in sections.items():
        if name == "project":
            continue

        if not isinstance(data, dict):
            continue

        status = data.get("status", "Unknown")
        print(f"{name.replace('_', ' ').title()}: {status}")

    diagnostics = report.get("diagnostics", {})

    if isinstance(diagnostics, dict):
        findings = diagnostics.get("findings", [])

        print("\nDIAGNOSTICS")
        print("-" * 65)
        print(
            f"Total findings: "
            f"{diagnostics.get('finding_count', len(findings))}"
        )
        print(f"Errors: {diagnostics.get('error_count', 'Unknown')}")
        print(f"Warnings: {diagnostics.get('warning_count', 'Unknown')}")
        print(f"Information: {diagnostics.get('info_count', 'Unknown')}")

        for finding in findings:
            if isinstance(finding, dict):
                print(
                    f"\n[{finding.get('severity', 'unknown').upper()}] "
                    f"{finding.get('code', 'UNKNOWN')}"
                )
                print(f"Message: {finding.get('message', '')}")

    errors = report.get("collection_errors", [])

    if errors:
        print("\nREPORT COLLECTION ERRORS")
        print("-" * 65)

        for error in errors:
            print(
                f"{error.get('section', 'unknown')}: "
                f"{error.get('message', '')}"
            )

    print("\n" + "=" * 65)
    print("              PROJECT REPORT COMPLETED")
    print("=" * 65)


def save_project_report(report, output_path, format="json"):
    """
    Save a report explicitly as JSON or Markdown.

    This function writes only to the output path supplied by the caller.
    It does not modify the inspected project unless that path points
    inside the project directory.
    """

    if not isinstance(report, dict):
        raise TypeError("Report must be a dictionary.")

    if format not in {"json", "markdown"}:
        raise ValueError(
            "Unsupported format. Choose 'json' or 'markdown'."
        )

    destination = Path(output_path).expanduser()

    if destination.exists() and destination.is_dir():
        raise ValueError("Output path must be a file, not a directory.")

    if format == "json":
        content = render_json_report(report)
    else:
        content = render_markdown_report(report)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination.write_text(
        content,
        encoding="utf-8",
    )

    return {
        "saved": True,
        "format": format,
        "output_path": str(destination.resolve()),
        "character_count": len(content),
    }
