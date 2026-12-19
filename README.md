# toml-tale

Write your project rules once, in TOML. `tale` tells on whatever breaks them.

toml-tale is a command line tool with two jobs:

- **Check:** run linters and your own structure rules with one command and one exit code.
- **Scaffold:** start new projects that already follow those rules.

It is built for people who code with AI agents and want a check that does not depend on the prompt.

## Status

Early development. Only `tale --version` and `tale --help` work today.

| Command | What it will do | Status |
| --- | --- | --- |
| `tale check` | Check changed files and the project structure | Next |
| `tale new` | Create a project from a template | Planned |

## Run from source

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11 or newer.

```bash
git clone https://github.com/CauaDecoder/toml-tale
cd toml-tale
uv sync
uv run tale --version
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODING_STANDARDS.md](CODING_STANDARDS.md).

## License

MIT. See [LICENSE](LICENSE).
