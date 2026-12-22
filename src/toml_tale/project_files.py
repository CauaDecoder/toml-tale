"""Finds the files of a project on disk."""

from collections.abc import Collection, Iterator
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath

from toml_tale.errors import TaleError
from toml_tale.processes import run_process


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


def select_changed_files(
    folder: Path, files: tuple[PurePosixPath, ...]
) -> tuple[PurePosixPath, ...]:
    """Keep the files that differ from the last commit, including new ones."""
    # Git reports paths from the root of the repository, which may be above the folder.
    prefix = run_git(folder, "rev-parse", "--show-prefix").rstrip("\n")
    status = run_git(
        folder, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", "--", "."
    )
    # Each entry is a two-letter state, a space and the path.
    changed = {entry[3:].removeprefix(prefix) for entry in status.split("\0")}
    return tuple(file for file in files if str(file) in changed)


def run_git(folder: Path, *arguments: str) -> str:
    result = run_process(["git", *arguments], folder)
    if result.returncode != 0:
        raise TaleError(
            f"cannot find the changed files: {result.stderr.strip()}. "
            "Run without --changed to check the whole project."
        )
    return result.stdout
