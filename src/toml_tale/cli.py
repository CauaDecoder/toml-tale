"""Command line entry point."""

import argparse
from collections.abc import Sequence
from importlib.metadata import version


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tale",
        description="Checks and scaffolds projects from rules written in one TOML file.",
    )
    parser.add_argument("--version", action="version", version=f"tale {version('toml-tale')}")
    return parser


def main(arguments: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(arguments)
    parser.print_help()
    return 0
