# Contributing

## Setup

Install [uv](https://docs.astral.sh/uv/), then run `uv sync`.

## Checks

```bash
uv run ruff format --check .
uv run ruff check .
uv run pyright
uv run pytest
```

CI runs the same four commands on Linux and Windows.

## Pull requests

Describe the visible result, the checks you ran and any known limitation. Link the issue that holds the spec.
