"""Runs external programs."""

import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

from toml_tale.errors import TaleError


def run_process(command: Sequence[str], folder: Path) -> subprocess.CompletedProcess[str]:
    # On Windows, tools such as npm are .cmd files, found only by their full path.
    program = shutil.which(command[0])
    if program is None:
        raise TaleError(f"`{command[0]}` not found. Install it or fix the command.")
    try:
        return subprocess.run(
            [program, *command[1:]],
            cwd=folder,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as error:
        raise TaleError(f"cannot run `{command[0]}`: {error.strerror}.") from error
