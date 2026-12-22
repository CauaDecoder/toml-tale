"""Finds the files of a project on disk."""

from collections.abc import Collection, Iterator
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath

from toml_tale.errors import TaleError


def list_files(folder: Path, exclude: Collection[str]) -> tuple[PurePosixPath, ...]:
    """List files relative to the folder, skipping excluded file and folder names."""
    try:
        found = [file.relative_to(folder).as_posix() for file in walk_files(folder, exclude)]
    except OSError as error:
        raise TaleError(f"cannot list {error.filename}: {error.strerror}.") from error
    return tuple(PurePosixPath(file) for file in sorted(found))


def walk_files(folder: Path, exclude: Collection[str]) -> Iterator[Path]:
    for entry in folder.iterdir():
        if any(fnmatchcase(entry.name, pattern) for pattern in exclude):
            continue
        if entry.is_dir() and not entry.is_symlink():
            yield from walk_files(entry, exclude)
        else:
            yield entry
