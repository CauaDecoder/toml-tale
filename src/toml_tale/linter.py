"""Adapts an external command, such as a linter, to a check."""

import shlex
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import chain

from toml_tale.checks import Project, Violation, matches_any
from toml_tale.processes import run_process

FILES_PLACEHOLDER = "{files}"


@dataclass(frozen=True)
class Linter:
    name: str
    command: tuple[str, ...]
    files: tuple[str, ...]
    fix: str

    def find_violations(self, project: Project) -> list[Violation]:
        targets = self._select_targets(project)
        if FILES_PLACEHOLDER in self.command and not targets:
            return []

        command = fill_placeholder(self.command, targets)
        result = run_process(command, project.folder)
        if result.returncode == 0:
            return []
        output = (result.stdout + result.stderr).strip()
        message = f"failed with exit code {result.returncode}\n{output}"
        return [Violation(shlex.join(command), self.name, message, self.fix)]

    def _select_targets(self, project: Project) -> list[str]:
        if project.changed_files is None:
            return ["."]
        return [str(file) for file in project.changed_files if matches_any(file, self.files)]


def fill_placeholder(command: Sequence[str], targets: Sequence[str]) -> list[str]:
    parts = [targets if part == FILES_PLACEHOLDER else [part] for part in command]
    return list(chain.from_iterable(parts))
