from pathlib import Path

import pytest

from toml_tale.cli import main

README_RULE = """
[[rules]]
name = "readme-exists"
type = "required-path"
path = "README.md"
fix = "Create a README.md."
"""

FORBIDDEN_RULE = """
[[rules]]
name = "no-build-output"
type = "forbidden-path"
path = "build*"
fix = "Delete the build folder."
"""

FILE_NAME_RULE = """
[[rules]]
name = "snake-case"
type = "file-name"
files = ["src/*.py"]
pattern = '[a-z_]+\\.py'
fix = "Rename the file to snake_case."
"""


def write_project(folder: Path, config: str, *files: str) -> None:
    (folder / "tale.toml").write_text(config, encoding="utf-8")
    for file in files:
        path = folder / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()


def test_project_that_follows_every_rule_passes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = README_RULE + FORBIDDEN_RULE + FILE_NAME_RULE
    write_project(tmp_path, config, "README.md", "src/app/main_menu.py")

    assert main(["check", str(tmp_path)]) == 0
    assert capsys.readouterr().out == "3 checks, 0 violations.\n"


def test_current_folder_is_checked_by_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_project(tmp_path, README_RULE)
    monkeypatch.chdir(tmp_path)

    assert main(["check"]) == 1


def test_missing_file_is_reported_with_rule_and_fix(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_project(tmp_path, README_RULE)

    assert main(["check", str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "README.md: readme-exists: required path is missing" in output
    assert "fix: Create a README.md." in output


def test_folder_with_files_satisfies_a_required_path(tmp_path: Path) -> None:
    write_project(tmp_path, README_RULE.replace("README.md", "docs/"), "docs/guide/start.md")

    assert main(["check", str(tmp_path)]) == 0


def test_forbidden_folder_is_reported_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_project(tmp_path, FORBIDDEN_RULE, "build/a.txt", "build/lib/b.txt")

    assert main(["check", str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "build: no-build-output: path is not allowed" in output
    assert "1 checks, 1 violations." in output


def test_wrong_file_name_is_reported_only_for_selected_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_project(tmp_path, FILE_NAME_RULE, "src/app/MainMenu.py", "tools/OtherFile.py")

    assert main(["check", str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "src/app/MainMenu.py: snake-case: file name does not match" in output
    assert "OtherFile.py" not in output


def test_excluded_folder_is_ignored_at_any_depth(tmp_path: Path) -> None:
    config = 'exclude = [".venv"]\n' + FILE_NAME_RULE
    write_project(tmp_path, config, "src/.venv/BadName.py")

    assert main(["check", str(tmp_path)]) == 0
