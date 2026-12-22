"""Adapts an external command, such as a linter, to a check."""

import shlex
from dataclasses import dataclass

from toml_tale.checks import Project, Violation
from toml_tale.processes import run_process


@dataclass(frozen=True)
class Linter:
    name: str
    command: tuple[str, ...]
    fix: str

    def find_violations(self, project: Project) -> list[Violation]:
        result = run_process(self.command, project.folder)
        if result.returncode == 0:
            return []
        output = (result.stdout + result.stderr).strip()
        message = f"failed with exit code {result.returncode}\n{output}"
        return [Violation(shlex.join(self.command), self.name, message, self.fix)]
