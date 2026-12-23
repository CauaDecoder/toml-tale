"""Creates a project from the bundled template."""

import keyword
import re
import sys
from collections.abc import Iterator
from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path, PurePosixPath
from string import Template

from toml_tale.errors import TaleError

TEMPLATE_SUFFIX = ".tmpl"
PACKAGE_PLACEHOLDER = "package_name"

NAME_PATTERN = re.compile(r"[a-z][a-z0-9]*([-_][a-z0-9]+)*")
# Keeps the lines that contain the name within the line length of the template.
NAME_MAX_LENGTH = 40
# Names that would hide something the new project itself needs.
RESERVED_NAMES = {"pyright", "pytest", "ruff", "tests"}


def create_project(name: str, parent: Path) -> Path:
    validate_name(name)
    contents = render_template(name)
    folder = parent / name
    try:
        folder.mkdir()
        write_files(folder, contents)
    except FileExistsError as error:
        raise TaleError(f"{folder} already exists. Choose another name or remove it.") from error
    except OSError as error:
        raise TaleError(f"cannot create {folder}: {error.strerror}.") from error
    return folder


def validate_name(name: str) -> None:
    if not NAME_PATTERN.fullmatch(name) or len(name) > NAME_MAX_LENGTH:
        raise TaleError(
            f"`{name}` is not a valid project name. Start with a letter and use up to "
            f"{NAME_MAX_LENGTH} lowercase letters, digits and single hyphens, such as my-project."
        )
    package = to_package_name(name)
    if keyword.iskeyword(package) or package in sys.stdlib_module_names | RESERVED_NAMES:
        raise TaleError(f"`{name}` is already used by Python or its tools. Choose another name.")


def to_package_name(project_name: str) -> str:
    return project_name.replace("-", "_")


def render_template(project_name: str) -> dict[PurePosixPath, str]:
    """Return the text of every file of the new project by its path."""
    package = to_package_name(project_name)
    names = {"project_name": project_name, "package_name": package}
    contents: dict[PurePosixPath, str] = {}
    for path, source in walk_template(files("toml_tale") / "templates" / "python", PurePosixPath()):
        target = str(path).replace(PACKAGE_PLACEHOLDER, package).removesuffix(TEMPLATE_SUFFIX)
        template = Template(source.read_text(encoding="utf-8"))
        contents[PurePosixPath(target)] = template.substitute(names)
    return contents


def walk_template(
    folder: Traversable, path: PurePosixPath
) -> Iterator[tuple[PurePosixPath, Traversable]]:
    for entry in folder.iterdir():
        if entry.is_dir():
            yield from walk_template(entry, path / entry.name)
        else:
            yield path / entry.name, entry


def write_files(folder: Path, contents: dict[PurePosixPath, str]) -> None:
    for path, text in contents.items():
        file = folder / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8", newline="\n")
