"""What every check receives and returns."""

from collections.abc import Iterable
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath
from typing import Protocol


@dataclass(frozen=True)
class Project:
    folder: Path
    files: tuple[PurePosixPath, ...]
    changed_files: tuple[PurePosixPath, ...] | None = None
    """Set only when linters should look at the changed files instead of the whole project."""


@dataclass(frozen=True)
class Violation:
    location: str
    rule: str
    message: str
    fix: str


class Check(Protocol):
    def find_violations(self, project: Project) -> list[Violation]: ...


def find_all_violations(checks: Iterable[Check], project: Project) -> list[Violation]:
    return [violation for check in checks for violation in check.find_violations(project)]


def matches_any(path: PurePosixPath, patterns: Iterable[str]) -> bool:
    return any(fnmatchcase(str(path), pattern) for pattern in patterns)
