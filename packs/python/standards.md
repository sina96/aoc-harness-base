# Python standards for AoC code

For **post-solve review and test help only**. Hints are about the puzzle. Read up to the `standards` level: light = Light, strict = Light + Strict. Give the reason and the level for each point, and let the learner make the change.
Sources: PEP 8 · PEP 20 · docs.astral.sh/ruff

## Light
- **Formatter first:** `uvx ruff format .` before a review; `uvx ruff check .` is clean.
- **Names:** `snake_case` for functions and variables, `PascalCase` for classes, `UPPER_SNAKE_CASE` for module constants.
- **Shape:** `part1(data: str) -> int` / `part2` are pure; I/O sits under `if __name__ == "__main__":`.
- **Use the standard library:** `collections`, `itertools`, `functools.cache` before hand-rolled versions.
- **Comprehensions** when they fit on a line or two; a plain loop when they don't.
- **Tuples or `@dataclass(frozen=True)`** for points and states (hashable, readable).
- **Tests:** pytest functions with plain `assert`, one per part from the example.

## Strict
- **Type hints everywhere**, checked with `uvx pyright` or `uvx mypy .`.
- **Wider ruff rules:** `uvx ruff check --select E,F,I,B,UP,SIM,PERF .`.
- **Parse into types** (dataclasses or `NamedTuple`) instead of passing lists of strings around.
- **Docstrings** on shared helpers in `aoc/`.

## Skip for AoC
Classes for every day, abstract base classes, logging setup, argparse CLIs, packaging, exception hierarchies for trusted input.

## Tooling
- format: `uvx ruff format .` · lint: `uvx ruff check .` · strict: `uvx ruff check --select E,F,I,B,UP,SIM,PERF .`
