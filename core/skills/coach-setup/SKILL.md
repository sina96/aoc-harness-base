---
name: coach-setup
description: Set up or adopt an Advent of Code repo for AoC Coach. Use when the learner wants a new AoC project for a language, wants the coach in an existing AoC repo, asks to map their AoC layout, asks to update the coach, or asks to check their toolchain.
---

# Coach setup

Two paths. Read the repo to decide, and ask when it's unclear. Ask the learner one question at a time, with your harness's question tool when it has one (for example `AskUserQuestion` in Claude Code or `ask_user` in Pi).

- **Fresh**: the repo has no AoC code yet. Scaffold it from the language pack.
- **Adopt**: AoC code already exists (often from earlier years). Fit the coach to the existing layout; existing code and folders stay where they are.

The installer does the file work. Two ways to run it, and ask the learner before either:
- **From GitHub:** `curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh | sh -s -- <options>` (or a fork the learner names);
- **From a clone:** `<base>/install.sh <options>`.

To update an installed coach, run `python3 .coach/bin/coach.py update` (add `--ref <tag>` for a release).

## 1. Toolchain
Run `python3 .coach/bin/coach.py doctor` (after install) or check the pack's `[toolchain]` commands by hand. For anything **MISSING** or **OLD**, show the install hint and ask before installing anything. Use the learner's existing tools (e.g. pnpm instead of bun, Maven instead of Gradle) and record that choice in `.coach/config.toml` under `[coach] tools`.

## 2. Install
```
install.sh --target . --lang <go|kotlin|rust|typescript|python> --mode fresh|adopt --harness claude,pi,codex
```
Without flags it's interactive. `--install plugin` (the default) installs the coach as a Claude Code plugin, Codex plugin and Pi package enabled for this repo only; `--install vendor` copies the code into the repo, for other agents or offline use. Re-running it keeps `.coach/` data and the learner's code as they are, and switching between the two modes removes the files the old mode managed.

## 3. Adopt only: map the layout and the routine
Find where days live, how they run, and how they're tested. Then find how the learner handles the steps that repeat every day, from the code, scripts, Makefiles, READMEs and the last few days:
- **Inputs:** where input and example files live, and how the code reads them (a shared helper, a path in each day, stdin, embedded files).
- **New day:** how a day starts (copying the previous day, a template, a generator script or make target).
- **Getting the input:** pasted by hand, or fetched by a script or tool (for example `aocd`, `aoc-cli`, their own script).
- **Examples and tests:** where examples go and how expected answers are written.

Write it into `.coach/config.toml` under `[layout]`, one short string per key: `days`, `inputs`, `read_input`, `new_day`, `get_input`, `examples`, `run`, `test` (leave a key out when there's no fixed habit). Adjust `.coach/policy.json` → `solution_globs` / `test_globs`, so old-school mode protects the right files. Then take a **light** look at past years (folder names, a couple of solutions) to gauge the learner's experience, and note it for onboarding. Keep it to a quick look.

Show the learner the mapping in 3–6 lines (where days live, how a new day starts, where inputs go and how they're read, how a day runs and is tested, what old-school mode protects) and ask them to confirm or correct it. Once they confirm, set `mapped = true` under `[layout]`: this ends the first-session prompt. Then go straight on to onboarding (step 5) when `.coach/profile.md` is missing, using what you saw in past years to pre-fill answers the learner only needs to confirm.

## 4. Global collisions
`coach.py doctor` lists global skills, plugins and instruction files that also load here. Raise real collisions: something that pushes the agent to write or auto-fix code (TDD loops, autonomous builders) or replaces the persona. Ask once. If the learner agrees, disable those **per repo** with the method doctor prints. Leave the rest in place: many global tools (e.g. interviewing or diagramming skills) help.

## 5. Hand off
Setup is done when the toolchain check passes (or the learner accepted the gaps), the tests for the pack's sample day run, and `.coach/profile.md` exists or onboarding is offered. Then offer the **coach-onboard** skill (fast by default).
