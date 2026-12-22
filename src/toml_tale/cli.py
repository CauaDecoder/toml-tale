"""Command line entry point."""

import argparse
import io
import sys
from collections.abc import Sequence
from importlib.metadata import version
from pathlib import Path

from toml_tale.checks import Project, Violation, find_all_violations
from toml_tale.config import load_config
from toml_tale.errors import TaleError
from toml_tale.project_files import list_files, select_changed_files
from toml_tale.scaffold import create_project

EXIT_OK = 0
EXIT_VIOLATIONS = 1
EXIT_ERROR = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tale",
        description="Checks and scaffolds projects from rules written in one TOML file.",
    )
    parser.add_argument("--version", action="version", version=f"tale {version('toml-tale')}")
    commands = parser.add_subparsers(title="commands")

    check = commands.add_parser("check", help="check a project against its tale.toml")
    check.add_argument("folder", nargs="?", type=Path, default=Path(), help="default: this folder")
    check.add_argument(
        "--changed",
        action="store_true",
        help="give linters only the files that differ from the last commit",
    )
    check.set_defaults(run=run_check)

    new = commands.add_parser("new", help="create a Python project that passes tale check")
    new.add_argument("name", help="project name, such as my-project")
    new.set_defaults(run=run_new)
    return parser


def main(arguments: Sequence[str] | None = None) -> int:
    replace_unprintable_characters()
    parser = build_parser()
    options = parser.parse_args(arguments)
    if "run" not in options:
        parser.print_help()
        return EXIT_OK
    try:
        return options.run(options)
    except TaleError as error:
        print(f"tale: error: {error}", file=sys.stderr)
        return EXIT_ERROR


def run_check(options: argparse.Namespace) -> int:
    folder: Path = options.folder
    config = load_config(folder)
    files = list_files(folder, config.exclude)
    changed_files = select_changed_files(folder, files) if options.changed else None
    project = Project(folder, files, changed_files)

    violations = find_all_violations(config.checks, project)
    for violation in violations:
        print(format_violation(violation))
    print(f"{len(config.checks)} checks, {len(violations)} violations.")
    return EXIT_VIOLATIONS if violations else EXIT_OK


def run_new(options: argparse.Namespace) -> int:
    folder = create_project(options.name, Path())
    print(f"Created {folder}. Next: cd {folder}, then run `tale check`.")
    return EXIT_OK


def format_violation(violation: Violation) -> str:
    return f"{violation.location}: {violation.rule}: {violation.message}\n  fix: {violation.fix}\n"


def replace_unprintable_characters() -> None:
    """Keep a character the terminal cannot show from ending in a stack trace."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="backslashreplace")
