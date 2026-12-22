"""Structure rules: each one looks only at the list of project files."""

import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from toml_tale.checks import Project, Violation, matches_any


@dataclass(frozen=True)
class RequiredPath:
    name: str
    path: PurePosixPath
    fix: str

    def find_violations(self, project: Project) -> list[Violation]:
        if any(self.path in (file, *file.parents) for file in project.files):
            return []
        return [Violation(str(self.path), self.name, "required path is missing", self.fix)]


@dataclass(frozen=True)
class ForbiddenPath:
    name: str
    pattern: str
    fix: str

    def find_violations(self, project: Project) -> list[Violation]:
        matches = {self._find_topmost_match(file) for file in project.files}
        found = sorted(match for match in matches if match is not None)
        return [Violation(str(path), self.name, "path is not allowed", self.fix) for path in found]

    def _find_topmost_match(self, file: PurePosixPath) -> PurePosixPath | None:
        folders_then_file = (*reversed(file.parents), file)
        return next((path for path in folders_then_file if matches_any(path, [self.pattern])), None)


@dataclass(frozen=True)
class FileName:
    name: str
    files: tuple[str, ...]
    pattern: re.Pattern[str]
    fix: str

    def find_violations(self, project: Project) -> list[Violation]:
        message = f"file name does not match {self.pattern.pattern}"
        return [
            Violation(str(file), self.name, message, self.fix)
            for file in project.files
            if matches_any(file, self.files) and not self.pattern.fullmatch(file.name)
        ]
