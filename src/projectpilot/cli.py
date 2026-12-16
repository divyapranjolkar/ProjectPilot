
import argparse
import pprint
import sys
from pathlib import Path

from projectpilot.dependencies import (
    inspect_dependencies,
    print_dependency_report,
)

from projectpilot.diagnostics import (
    diagnose_project,
    print_diagnostic_report,
)

from projectpilot.environment import (
    inspect_environment,
    print_environment_report,
)

from projectpilot.execution import (
    discover_entry_points,
    generate_launch_command,
    print_execution_report,
)

from projectpilot.inspector import (
    inspect_project,
    print_report,
)

from projectpilot.project_creator import create_project

from projectpilot.report_generator import (
    generate_project_report,
    print_project_report,
    save_project_report,
)

from projectpilot.test_executor import (
    execute_tests,
    prepare_test_execution,
    print_test_execution_report,
)

from projectpilot.test_manager import (
    detect_testing_frameworks,
    discover_tests,
    generate_test_command,
    print_test_command_report,
    print_test_discovery_report,
    print_testing_framework_report,
)


def _print_object(value):
    """Print a returned object in a readable format."""
    pprint.pprint(value, sort_dicts=False)


def command_inspect(args):
    report = inspect_project(args.project)
    print_report(report)
    return 0


def command_environment(args):
    report = inspect_environment(args.project)
    print_environment_report(report)
    return 0


def command_dependencies(args):
    report = inspect_dependencies(args.project)
    print_dependency_report(report)
    return 0


def command_discover(args):
    report = discover_entry_points(args.project)
    print_execution_report(report)
    return 0


def command_launch_command(args):
    result = generate_launch_command(
        args.project,
        args.entry_point,
    )

    _print_object(result)

    print(
        "\nProjectPilot only generated the launch command. "
        "It did not execute the application."
    )

    return 0


def command_tests(args):
    discovery_report = discover_tests(args.project)
    print_test_discovery_report(discovery_report)

    framework_report = detect_testing_frameworks(args.project)
    print_testing_framework_report(framework_report)

    command_report = generate_test_command(
        args.project,
        framework_report=framework_report,
        test_path=args.test_path,
    )

    print_test_command_report(command_report)

    print(
        "\nProjectPilot discovered the tests and generated a command. "
        "It did not execute the tests."
    )

    return 0


def command_run_tests(args):
    execution_plan = prepare_test_execution(
        args.project,
        test_path=args.test_path,
        timeout=args.timeout,
    )

    print("\nTEST EXECUTION PLAN")
    print("=" * 60)
    _print_object(execution_plan)

    if not args.approve:
        print("\nExecution was not approved.")
        print(
            "To execute this test plan, run the command again "
            "with the --approve flag."
        )
        return 0

    print("\nExplicit approval received. Executing tests...")

    execution_report = execute_tests(
        execution_plan,
        approved=True,
        timeout=args.timeout,
    )

    print_test_execution_report(execution_report)

    return 0


def command_diagnose(args):
    report = diagnose_project(args.project)
    print_diagnostic_report(report)
    return 0


def command_report(args):
    report = generate_project_report(args.project)
    print_project_report(report)

    if args.output is not None:
        save_project_report(
            report,
            args.output,
            format=args.format,
        )

        print(f"\nReport saved to: {args.output}")

    return 0


def command_create(args):
    """Create a new Python project."""
    result = create_project(
        args.project,
        create_venv=not args.no_venv,
    )

    print("\nPROJECT CREATION RESULT")
    print("=" * 60)
    _print_object(result)

    project_path = Path(args.project).resolve()

    if not args.no_venv:
        activation_script = (
            project_path / ".venv" / "Scripts" / "Activate.ps1"
        )

        print("\nTo activate the new virtual environment in PowerShell:")
        print(f'  & "{activation_script}"')

    print("\nTo enter the new project directory:")
    print(f'  cd "{project_path}"')

    print("\nTo run the starter application:")
    print("  python main.py")

    print("\nTo run the starter tests:")
    print("  python -m unittest discover -s tests -v")

    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="projectpilot",
        description=(
            "Inspect, analyze, create, and manage Python project workflows."
        ),
        epilog=(
            "ProjectPilot does not automatically install dependencies "
            "or launch applications. Test execution requires explicit "
            "approval using --approve."
        ),
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Create a new Python project
    create_parser = subparsers.add_parser(
        "create",
        help="Create a new Python project.",
    )
    create_parser.add_argument(
        "project",
        type=Path,
        help="Destination directory for the new project.",
    )
    create_parser.add_argument(
        "--no-venv",
        action="store_true",
        help="Create the project without a virtual environment.",
    )
    create_parser.set_defaults(handler=command_create)

    # Inspect project
    inspect_parser = subparsers.add_parser(
        "inspect",
        help="Inspect project files and structure.",
    )
    inspect_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    inspect_parser.set_defaults(handler=command_inspect)

    # Inspect environment
    environment_parser = subparsers.add_parser(
        "environment",
        help="Inspect Python environments.",
    )
    environment_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    environment_parser.set_defaults(handler=command_environment)

    # Inspect dependencies
    dependencies_parser = subparsers.add_parser(
        "dependencies",
        help="Inspect declared and installed dependencies.",
    )
    dependencies_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    dependencies_parser.set_defaults(handler=command_dependencies)

    # Discover application entry points
    discover_parser = subparsers.add_parser(
        "discover",
        help="Discover application entry points.",
    )
    discover_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    discover_parser.set_defaults(handler=command_discover)

    # Generate application launch command
    launch_parser = subparsers.add_parser(
        "launch-command",
        help="Generate a launch command without executing it.",
    )
    launch_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    launch_parser.add_argument(
        "--entry-point",
        required=True,
        type=Path,
        help="Application entry-point file.",
    )
    launch_parser.set_defaults(handler=command_launch_command)

    # Discover tests and generate test command
    tests_parser = subparsers.add_parser(
        "tests",
        help="Discover tests and testing frameworks.",
    )
    tests_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    tests_parser.add_argument(
        "--test-path",
        type=Path,
        default=None,
        help="Optional test file or test directory.",
    )
    tests_parser.set_defaults(handler=command_tests)

    # Prepare and optionally execute tests
    run_tests_parser = subparsers.add_parser(
        "run-tests",
        help="Prepare a test plan and execute only with approval.",
    )
    run_tests_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    run_tests_parser.add_argument(
        "--test-path",
        type=Path,
        default=None,
        help="Optional test file or test directory.",
    )
    run_tests_parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Maximum execution time in seconds. Defaults to 300.",
    )
    run_tests_parser.add_argument(
        "--approve",
        action="store_true",
        help="Explicitly approve execution of the prepared test plan.",
    )
    run_tests_parser.set_defaults(handler=command_run_tests)

    # Diagnose project
    diagnose_parser = subparsers.add_parser(
        "diagnose",
        help="Run project diagnostics.",
    )
    diagnose_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    diagnose_parser.set_defaults(handler=command_diagnose)

    # Generate project report
    report_parser = subparsers.add_parser(
        "report",
        help="Generate a project report.",
    )
    report_parser.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="Project directory. Defaults to the current directory.",
    )
    report_parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to save the generated report.",
    )
    report_parser.add_argument(
        "--format",
        choices=["json", "markdown"],
        default="json",
        help="Report format. Defaults to json.",
    )
    report_parser.set_defaults(handler=command_report)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        return args.handler(args)

    except KeyboardInterrupt:
        print(
            "\nProjectPilot operation interrupted.",
            file=sys.stderr,
        )
        return 130

    except Exception as error:
        print(
            f"ProjectPilot error: {error}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
