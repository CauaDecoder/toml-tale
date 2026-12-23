# Contributing

## Setup

Install [uv](https://docs.astral.sh/uv/), then run `uv sync`.

## Checks

```bash
uv run ruff format --check .
uv run ruff check .
uv run pyright
uv run pytest
uv run tale check
```

CI runs the same five commands on Linux and Windows.

## Pull requests

Describe the visible result, the checks you ran and any known limitation. Link the issue that holds the spec.
