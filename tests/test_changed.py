import json
import subprocess
import sys
from pathlib import Path

import pytest

from toml_tale.cli import main

PRINT_TARGETS = "import sys; sys.exit('targets: ' + ' '.join(sys.argv[1:]))"


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    """A repository with one commit and a linter that fails, showing the files it was given."""
    config = f"""
[[commands]]
name = "show-targets"
run = {json.dumps([sys.executable, "-c", PRINT_TARGETS, "{files}"])}
files = ["*.py"]
fix = "None."
"""
    app = tmp_path / "app"
    app.mkdir()
    (app / "tale.toml").write_text(config, encoding="utf-8")
    (app / "same.py").touch()
    (app / "edited.py").touch()
    (app / "deleted.py").touch()
    run_git(tmp_path, "init", "--quiet")
    commit_all(tmp_path)
    return tmp_path


def run_git(folder: Path, *arguments: str) -> None:
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", *identity, *arguments], cwd=folder, check=True)


def commit_all(folder: Path) -> None:
    run_git(folder, "add", ".")
    run_git(folder, "-c", "commit.gpgsign=false", "commit", "--quiet", "--message", "Start")


def test_linter_receives_only_edited_and_new_files(
    repository: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    app = repository / "app"
    (app / "edited.py").write_text("x = 1\n", encoding="utf-8")
    (app / "new file é.py").touch()
    (app / "notes.txt").touch()
    (app / "deleted.py").unlink()

    assert main(["check", str(app), "--changed"]) == 1
    assert "targets: edited.py new file é.py\n" in capsys.readouterr().out


def test_linter_is_skipped_when_nothing_changed(repository: Path) -> None:
    assert main(["check", str(repository / "app"), "--changed"]) == 0


def test_linter_receives_the_whole_project_by_default(
    repository: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["check", str(repository / "app")]) == 1
    assert "targets: .\n" in capsys.readouterr().out


def test_structure_rules_still_see_unchanged_files(repository: Path) -> None:
    config = """
[[rules]]
name = "same-exists"
type = "required-path"
path = "same.py"
fix = "Create same.py."
"""
    (repository / "app/tale.toml").write_text(config, encoding="utf-8")

    assert main(["check", str(repository / "app"), "--changed"]) == 0


def test_changed_outside_a_repository_is_explained(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "tale.toml").touch()

    assert main(["check", str(tmp_path), "--changed"]) == 2
    assert "Run without --changed" in capsys.readouterr().err
