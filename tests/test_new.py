from pathlib import Path

import pytest

from toml_tale.cli import main


@pytest.fixture(autouse=True)
def run_inside_an_empty_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)


def test_new_project_passes_every_check(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["new", "my-project"]) == 0
    exit_code = main(["check", "my-project"])

    assert exit_code == 0, capsys.readouterr().out


def test_longest_name_keeps_the_code_within_the_line_length() -> None:
    main(["new", "a" * 40])

    lines = [line for file in Path().rglob("*.py") for line in file.read_text("utf-8").splitlines()]
    assert lines
    assert max(len(line) for line in lines) <= 100


def test_name_with_hyphens_becomes_a_package_with_underscores() -> None:
    main(["new", "my-project"])

    assert Path("my-project/src/my_project/__init__.py").is_file()
    assert 'name = "my-project"' in Path("my-project/pyproject.toml").read_text(encoding="utf-8")


def test_existing_folder_is_never_changed(capsys: pytest.CaptureFixture[str]) -> None:
    Path("my-project").mkdir()

    assert main(["new", "my-project"]) == 2
    assert "already exists" in capsys.readouterr().err
    assert list(Path("my-project").iterdir()) == []


@pytest.mark.parametrize("name", ["My-Project", "1app", "../app", "a--b", "", "a" * 41])
def test_invalid_name_is_explained(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["new", name]) == 2
    assert "not a valid project name" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["class", "json", "pytest"])
def test_name_used_by_python_is_explained(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["new", name]) == 2
    assert "already used by Python" in capsys.readouterr().err
