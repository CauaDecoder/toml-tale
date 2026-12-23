# toml-tale

Write your project rules once, in TOML. `tale` tells on whatever breaks them.

toml-tale is a command line tool with two jobs:

- **Check:** run linters and your own structure rules with one command and one exit code.
- **Scaffold:** start new projects that already follow those rules.

It is built for people who code with AI agents and want a check that does not depend on the prompt.

## Install

Requires [uv](https://docs.astral.sh/uv/), Python 3.11 or newer and git.

```bash
uv tool install git+https://github.com/CauaDecoder/toml-tale
tale --version
```

## Create a project

```bash
tale new my-project
cd my-project
tale check
```

The new project uses uv, ruff, pyright and pytest, and comes with its own `tale.toml`. An existing folder is never changed.

## Check a project

```bash
tale check              # this folder
tale check ../other     # another folder
tale check --changed    # linters see only the files that differ from the last commit
```

Each violation shows the file, the rule and how to fix it. For a linter, `tale` shows the command, then the linter's own output:

```text
src/app/MainMenu.py: snake-case-modules: file name does not match [a-z_][a-z0-9_]*\.py
  fix: Rename the file to snake_case.
```

| Exit code | Meaning |
| --- | --- |
| 0 | No violations |
| 1 | Violations found |
| 2 | Wrong usage, invalid `tale.toml` or missing tool |

> [!WARNING]
> `tale check` runs the commands written in `tale.toml`. Use it only on projects you trust.

## Write the rules

Rules live in a `tale.toml` at the root of the project. The [one used by toml-tale](tale.toml) is a full example.

```toml
# File and folder names to skip, at any depth.
exclude = [".git", ".venv", "__pycache__"]

[[rules]]
name = "readme-exists"
type = "required-path"
path = "README.md"
fix = "Create a README.md."

[[rules]]
name = "one-dependency-list"
type = "forbidden-path"
path = "requirements*.txt"
fix = "Move the dependencies to pyproject.toml."

[[rules]]
name = "snake-case-modules"
type = "file-name"
files = ["src/*.py"]
pattern = '[a-z_][a-z0-9_]*\.py'
fix = "Rename the file to snake_case."

[[commands]]
name = "ruff-check"
run = ["uv", "run", "ruff", "check", "{files}"]
files = ["*.py"]
fix = "Fix the lines above."
```

| Rule type | What it checks |
| --- | --- |
| `required-path` | The file, or a folder with at least one file, exists at `path` |
| `forbidden-path` | No file or folder matches the pattern in `path` |
| `file-name` | The name of every file selected by `files` matches the regular expression in `pattern` |

- **Patterns:** in `path` of `forbidden-path` and in `files`, `*` matches any text, including `/`. So `src/*.py` covers every folder inside `src`.
- **`{files}`:** becomes `.` in a normal check and the list of changed files with `--changed`. A command is skipped if no changed file matches its `files`.
- **Commands without `{files}`:** always run on the whole project. Use this for tools that need to see everything, such as type checkers and tests.
- **Structure rules:** always look at the whole project, even with `--changed`.

## Run from source

```bash
git clone https://github.com/CauaDecoder/toml-tale
cd toml-tale
uv sync
uv run tale check
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODING_STANDARDS.md](CODING_STANDARDS.md).

## License

MIT. See [LICENSE](LICENSE).
