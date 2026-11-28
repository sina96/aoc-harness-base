# aoc-harness-base

This repo builds **AoC Coach**, an Advent of Code tutor for coding agents. It's the source of the installer, the coach's rules and skills, the per-harness adapters and the language packs. Learners use it by installing it into their own AoC repo.

## Installing AoC Coach for a user

When the user asks you to install or set up AoC Coach, follow the procedure in [`llms.txt`](llms.txt): pick the target repo, the language, fresh or adopt, plugin or vendor, and the harnesses, confirm them with the user, then run `install.sh`. From this clone, use `./install.sh --target <their repo> …` with the same options.

## Working on this repo

- **Layout:**
  - `install.sh` + `install.py`: the installer.
  - `core/AGENTS.md`: the rules installed into learners' repos.
  - `core/skills/`: the nine `coach-*` skills.
  - `core/coach/bin/`: the Python 3.11+ engine (stdlib only).
  - `core/adapters/`: Claude Code, Codex and Pi.
  - `core/reports/`: HTML report kit.
  - `packs/`: one folder per language; the format is in `packs/SPEC.md`.
  - Plugin manifests: `.claude-plugin/`, `.codex-plugin/`, `.agents/plugins/`, `package.json`.
- **Lint:** `uvx ruff check . && uvx ruff format --check .`
- **Try a change end to end:** `./install.sh --target /tmp/aoc-test --lang go --install vendor --yes`, then in `/tmp/aoc-test`: `python3 .coach/bin/coach.py new-day 2026 1` and the pack's test command.
- **Images:** README images render from `assets/source/` with `render.sh` and are published to the `assets` branch with `publish.sh`; the PNG and GIF files stay out of `main`.
- **Background:** design decisions are in `docs/DESIGN.md`, research in `docs/research/`.
- **Writing style:** user-facing docs use plain, specific claims and plain punctuation (commas, colons, full stops), with emoji and em-dashes left out. Agent-facing text (skills, `core/AGENTS.md`) states the behaviour you want, in positive terms.
