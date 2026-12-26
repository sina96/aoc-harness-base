# Contributing to AoC Harness Base

Thanks for helping make AoC Coach better. Bug reports, new language packs, harness adapters and doc fixes are all welcome.

## Before you start

- For a bug, open an issue with the **Bug report** template and include the output of `python3 .coach/bin/coach.py doctor`.
- For a new feature or a larger change, open an issue first so we can agree on the approach before you write code.
- For a new language, use the **Language pack** template; [packs/SPEC.md](packs/SPEC.md) describes the format.

## Setting up

You need Python 3.11+, [uv](https://docs.astral.sh/uv/) for the lint tools, and the toolchain of any language pack you touch.

```sh
git clone https://github.com/sina96/aoc-harness-base
cd aoc-harness-base
```

[AGENTS.md](AGENTS.md) maps the repo. In short:
- `install.py` is the installer.
- `core/` holds the coach's rules, skills, engine and adapters.
- `packs/` holds one folder per language.
- `docs/` explains the design.

## Checking a change

```sh
uvx ruff check . && uvx ruff format --check .            # lint and format
uvx pyright install.py core/coach/bin core/reports/build.py
./install.sh --target /tmp/aoc-test --lang go --install vendor --yes
cd /tmp/aoc-test && python3 .coach/bin/coach.py new-day 2026 1 && go test ./2026/day01
```

For a language pack, run the checklist at the end of [packs/SPEC.md](packs/SPEC.md): a fresh day must pass the pack's own `format`, `lint` and `test` commands unchanged. For a change to the guard (`guard.py`) or the Pi extension (`coach.ts`), keep the two in sync: they enforce the same rules. Add a case to `tests/guard_cases.json` and run `python3 -m unittest discover tests && bun test tests/`; both read the same cases.

CI runs the lint, type check, guard tests and an install smoke test on every pull request.

## Pull requests

- Keep each pull request to one change, and describe what it changes and how you checked it.
- Update the docs in the same pull request when behaviour changes.
- Agent-facing text (skills, `core/AGENTS.md`) states the behaviour you want in positive terms. User-facing docs use plain, specific claims.
- README images come from the HTML in `assets/source/`. To change one, edit the HTML and run `assets/source/render.sh`, then include a screenshot in the pull request; the maintainer publishes the images.

## Code of conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md). By taking part, you agree to it.
