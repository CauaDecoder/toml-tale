# Guidelines for AI agents

toml-tale is a Python CLI, `tale`, that checks and scaffolds projects from rules written in TOML.

- Follow [CODING_STANDARDS.md](CODING_STANDARDS.md). It applies to this repository too.
- Before you finish, run every command under "Checks" in [CONTRIBUTING.md](CONTRIBUTING.md). All must pass.
- Never silence a rule (`noqa`, `type: ignore`, config changes) without asking first.
- Ask before adding a dependency.
- Keep each task under 300 changed lines, not counting tests and `uv.lock`. If it grows past that, stop and propose a split.
- Work on a branch. A person reviews and merges the pull request.
- Whoever implements a change does not review it. Review runs in a new session, with another model.
