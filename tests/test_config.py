from pathlib import Path

import pytest

from toml_tale.cli import main
from toml_tale.config import parse_config
from toml_tale.errors import TaleError

VALID_RULE = """
[[rules]]
name = "readme-exists"
type = "required-path"
path = "README.md"
fix = "Create a README.md."
"""


@pytest.mark.parametrize(
    ("config", "expected_message"),
    [
        ("exclude = [", "is not valid TOML"),
        ("[[rule]]", "unknown key `rule`"),
        ("[rules]", r"as a \[\[rules\]\] table"),
        ("rules = [1]", r"as a \[\[rules\]\] table"),
        ("exclude = 'build'", "`exclude` must be a list"),
        ("exclude = [1]", "`exclude` must be a list"),
        (VALID_RULE.replace("required-path", "size"), "unknown type `size`"),
        (VALID_RULE.replace("fix =", "fixes ="), "number 1: unknown key `fixes`"),
        (VALID_RULE.replace('"README.md"', "3"), "`path` is required"),
        (VALID_RULE.replace('"readme-exists"', '""'), "`name` is required"),
        (
            "[[rules]]\nname = 'a'\ntype = 'file-name'\nfiles = ['*']\npattern = '['\nfix = 'b'",
            "not a valid regular expression",
        ),
        (
            "[[rules]]\nname = 'a'\ntype = 'file-name'\npattern = 'a'\nfix = 'b'",
            "`files` is required",
        ),
        ("[[commands]]\nname = 'a'\nfix = 'b'", "`run` is required"),
        ("[[commands]]\nname = 'a'\nrun = 'ruff'\nfix = 'b'", "`run` must be a list"),
        (
            "[[commands]]\nname = 'a'\nrun = ['ruff']\nfiles = ['*.py']\nfix = 'b'",
            "`files` only works with {files}",
        ),
    ],
)
def test_invalid_config_is_explained(config: str, expected_message: str) -> None:
    with pytest.raises(TaleError, match=expected_message):
        parse_config(config)


def test_malformed_toml_ends_with_a_message_and_exit_code_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "tale.toml").write_text("[[rules]\n", encoding="utf-8")

    assert main(["check", str(tmp_path)]) == 2
    assert capsys.readouterr().err.startswith("tale: error: tale.toml is not valid TOML")


def test_missing_config_is_explained(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["check", str(tmp_path)]) == 2
    assert "tale.toml not found" in capsys.readouterr().err


def test_config_that_is_not_utf8_is_explained(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "tale.toml").write_bytes(b"# caf\xe9")

    assert main(["check", str(tmp_path)]) == 2
    assert "not valid UTF-8" in capsys.readouterr().err


def test_config_with_a_byte_order_mark_is_accepted(tmp_path: Path) -> None:
    (tmp_path / "tale.toml").write_text("exclude = []", encoding="utf-8-sig")

    assert main(["check", str(tmp_path)]) == 0
