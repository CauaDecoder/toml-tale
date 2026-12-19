# Coding standards

Code here is written to be read by people first. Items marked **(auto)** fail the checks; the others are for review.

## Names

- A name says what the thing is or does: `changed_files`, not `cf` or `data`.
- Functions start with a verb. Booleans read as a yes/no question: `is_tracked`, `has_errors`.
- Follow PEP 8 casing. **(auto)**

## Shape

- At most two levels of nesting. **(auto)** Return early instead of adding an `else`.
- At most 4 parameters and 25 statements per function. **(auto)**
- One responsibility per function and per module.
- One step per line. Split dense expressions and name the parts.

## Comments

- Use a short comment as the title of a block when a function has distinct steps.
- Otherwise, comment only to explain why. The code already says what.
- No commented-out code. **(auto)**

## Design

- Apply SOLID. Depend on small `Protocol`s, not on concrete tools.
- Use a GoF pattern once two real variations exist. Before that, write the direct version.
- Keep I/O (files, git, subprocesses, printing) at the edges and the rules pure.

## Errors

- An expected failure ends in a clear message that says how to fix it, never a stack trace.
- Never catch a bare `Exception`. **(auto)**

## Tests

- Test behavior through the public function, not internal details.
- The test name states the expected result: `test_missing_folder_is_reported`.

## Example

```python
# Avoid
def proc(d, f):
    r = []
    for x in d:
        if x.suffix == ".py":
            if x in f:
                r.append(x)
    return r


# Prefer
def select_changed_python_files(files: Iterable[Path], changed: set[Path]) -> list[Path]:
    return [file for file in files if file.suffix == ".py" and file in changed]
```
