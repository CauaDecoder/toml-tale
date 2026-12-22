import json
import sys
from pathlib import Path

import pytest

from toml_tale.cli import main


def write_command(folder: Path, *command: str) -> None:
    config = f"""
[[commands]]
name = "my-linter"
run = {json.dumps(command)}
fix = "Follow the advice above."
"""
    (folder / "tale.toml").write_text(config, encoding="utf-8")


def test_command_that_succeeds_passes(tmp_path: Path) -> None:
    write_command(tmp_path, sys.executable, "-c", "pass")

    assert main(["check", str(tmp_path)]) == 0


def test_command_that_fails_is_reported_with_its_output_and_fix(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_command(tmp_path, sys.executable, "-c", "import sys; sys.exit('a.py:1: too long')")

    assert main(["check", str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "my-linter: failed with exit code 1\na.py:1: too long\n" in output
    assert "fix: Follow the advice above." in output


def test_command_runs_in_the_project_folder(tmp_path: Path) -> None:
    code = "from pathlib import Path; Path('was_here').touch()"
    write_command(tmp_path, sys.executable, "-c", code)

    main(["check", str(tmp_path)])

    assert (tmp_path / "was_here").exists()


def test_missing_program_is_explained(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write_command(tmp_path, "program-that-does-not-exist")

    assert main(["check", str(tmp_path)]) == 2
    assert "`program-that-does-not-exist` not found" in capsys.readouterr().err
