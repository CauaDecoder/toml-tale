"""Typed access to TOML tables, with errors that name the table and the key."""

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from typing import cast

from toml_tale.errors import TaleError


@dataclass(frozen=True)
class TomlTable:
    label: str
    values: Mapping[str, object]

    def reject_unknown_keys(self, known: Collection[str]) -> None:
        unknown = sorted(set(self.values) - set(known))
        if unknown:
            allowed = ", ".join(sorted(known))
            raise TaleError(f"{self.label}: unknown key `{unknown[0]}`. Use one of: {allowed}.")

    def read_text(self, key: str) -> str:
        value = self.values.get(key)
        if not isinstance(value, str) or not value.strip():
            raise TaleError(f"{self.label}: `{key}` is required and must be a non-empty string.")
        return value

    def read_texts(self, key: str) -> tuple[str, ...]:
        """Return the strings under an optional key."""
        problem = f"{self.label}: `{key}` must be a list of non-empty strings."
        items = self._read_list(key, problem)
        texts = tuple(item for item in items if isinstance(item, str) and item.strip())
        if len(texts) != len(items):
            raise TaleError(problem)
        return texts

    def read_required_texts(self, key: str) -> tuple[str, ...]:
        texts = self.read_texts(key)
        if not texts:
            raise TaleError(f"{self.label}: `{key}` is required and must have at least one item.")
        return texts

    def read_tables(self, key: str) -> list["TomlTable"]:
        """Return the tables under an optional key."""
        problem = f"{self.label}: write each item of `{key}` as a [[{key}]] table."
        items = self._read_list(key, problem)
        if not all(isinstance(item, dict) for item in items):
            raise TaleError(problem)
        tables = cast("list[dict[str, object]]", items)
        return [
            TomlTable(f"{self.label}, [[{key}]] number {number}", table)
            for number, table in enumerate(tables, start=1)
        ]

    def _read_list(self, key: str, problem: str) -> list[object]:
        value = self.values.get(key, [])
        if not isinstance(value, list):
            raise TaleError(problem)
        return cast("list[object]", value)
