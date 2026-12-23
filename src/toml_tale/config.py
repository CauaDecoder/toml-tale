"""Turns `tale.toml` into checks."""

import re
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from toml_tale.checks import Check
from toml_tale.errors import TaleError
from toml_tale.linter import FILES_PLACEHOLDER, Linter
from toml_tale.rules import FileName, ForbiddenPath, RequiredPath
from toml_tale.toml_table import TomlTable

CONFIG_NAME = "tale.toml"


@dataclass(frozen=True)
class Config:
    exclude: tuple[str, ...]
    checks: tuple[Check, ...]


def load_config(folder: Path) -> Config:
    path = folder / CONFIG_NAME
    try:
        # Some Windows editors start UTF-8 files with a mark that TOML does not accept.
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as error:
        raise TaleError(f"{path} not found. Create it or pass the project folder.") from error
    except UnicodeDecodeError as error:
        raise TaleError(f"{path} is not valid UTF-8. Save it again as UTF-8.") from error
    except OSError as error:
        raise TaleError(f"cannot read {path}: {error.strerror}.") from error
    return parse_config(text)


def parse_config(text: str) -> Config:
    try:
        root = TomlTable(CONFIG_NAME, tomllib.loads(text))
    except tomllib.TOMLDecodeError as error:
        raise TaleError(f"{CONFIG_NAME} is not valid TOML: {error}. Fix the syntax.") from error

    root.reject_unknown_keys({"exclude", "rules", "commands"})
    rules = [build_rule(table) for table in root.read_tables("rules")]
    linters = [build_linter(table) for table in root.read_tables("commands")]
    return Config(exclude=root.read_texts("exclude"), checks=(*rules, *linters))


def build_linter(table: TomlTable) -> Check:
    table.reject_unknown_keys({"name", "run", "files", "fix"})
    command = table.read_required_texts("run")
    files = table.read_texts("files")
    if files and FILES_PLACEHOLDER not in command:
        raise TaleError(f"{table.label}: `files` only works with {FILES_PLACEHOLDER} in `run`.")
    return Linter(
        name=table.read_text("name"),
        command=command,
        files=files or ("*",),
        fix=table.read_text("fix"),
    )


def build_rule(table: TomlTable) -> Check:
    rule_type = table.read_text("type")
    build = RULE_BUILDERS.get(rule_type)
    if build is None:
        allowed = ", ".join(sorted(RULE_BUILDERS))
        raise TaleError(f"{table.label}: unknown type `{rule_type}`. Use one of: {allowed}.")
    return build(table)


def build_required_path(table: TomlTable) -> Check:
    table.reject_unknown_keys({"name", "type", "path", "fix"})
    path = PurePosixPath(table.read_text("path"))
    return RequiredPath(table.read_text("name"), path, table.read_text("fix"))


def build_forbidden_path(table: TomlTable) -> Check:
    table.reject_unknown_keys({"name", "type", "path", "fix"})
    return ForbiddenPath(table.read_text("name"), table.read_text("path"), table.read_text("fix"))


def build_file_name(table: TomlTable) -> Check:
    table.reject_unknown_keys({"name", "type", "files", "pattern", "fix"})
    return FileName(
        name=table.read_text("name"),
        files=table.read_required_texts("files"),
        pattern=read_regex(table, "pattern"),
        fix=table.read_text("fix"),
    )


def read_regex(table: TomlTable, key: str) -> re.Pattern[str]:
    try:
        return re.compile(table.read_text(key))
    except re.error as error:
        raise TaleError(
            f"{table.label}: `{key}` is not a valid regular expression: {error}."
        ) from error


RULE_BUILDERS: dict[str, Callable[[TomlTable], Check]] = {
    "required-path": build_required_path,
    "forbidden-path": build_forbidden_path,
    "file-name": build_file_name,
}
