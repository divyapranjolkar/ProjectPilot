
from projectpilot.inspector import (
    inspect_project,
    print_report,
)

from projectpilot.environment import (
    inspect_environment,
    print_environment_report,
)

from projectpilot.dependencies import (
    inspect_dependencies,
    print_dependency_report,
)

from projectpilot.execution import (
    detect_application_type,
    discover_entry_points,
    find_project_interpreters,
    generate_launch_command,
    print_execution_report,
)

from projectpilot.test_manager import (
    discover_tests,
    is_test_file,
    print_test_discovery_report,
    detect_testing_frameworks,
    print_testing_framework_report,
    generate_test_command,
    print_test_command_report,
)

from projectpilot.test_executor import (
    inspect_test_environment,
    prepare_test_execution,
    execute_tests,
    print_test_execution_report,
)

from projectpilot.diagnostics import (
    diagnose_project,
    print_diagnostic_report,
)

from projectpilot.report_generator import (
    generate_project_report,
    render_json_report,
    render_markdown_report,
    print_project_report,
    save_project_report,
)


__all__ = [
    # Project Inspector
    "inspect_project",
    "print_report",

    # Environment Inspector
    "inspect_environment",
    "print_environment_report",

    # Dependency Checker
    "inspect_dependencies",
    "print_dependency_report",

    # Execution Manager
    "detect_application_type",
    "discover_entry_points",
    "find_project_interpreters",
    "generate_launch_command",
    "print_execution_report",

    # Test Manager
    "discover_tests",
    "is_test_file",
    "print_test_discovery_report",
    "detect_testing_frameworks",
    "print_testing_framework_report",
    "generate_test_command",
    "print_test_command_report",

    # Test Execution Manager
    "inspect_test_environment",
    "prepare_test_execution",
    "execute_tests",
    "print_test_execution_report",

    # Diagnostic Engine
    "diagnose_project",
    "print_diagnostic_report",

    # Report Generator
    "generate_project_report",
    "render_json_report",
    "render_markdown_report",
    "print_project_report",
    "save_project_report",
]
