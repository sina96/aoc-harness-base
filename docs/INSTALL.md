# Installing AoC Coach

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-setup.png" alt="Choose your setup: a new AoC repo or an existing one, in plugin or vendor mode" width="760"></p>

You need Python 3.11 or newer for the coach's scripts, plus the toolchain for your language. The installer downloads itself from GitHub.

## A new AoC repo

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target ~/code/aoc-go --lang go
```

The installer creates the folder, scaffolds it from the language pack (for Go, `go.mod` and an input helper), runs the pack's setup command, installs the coach for your harnesses and checks your toolchain. Day files come later, when you start a day with the coach.

## An existing AoC repo

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target ~/code/aoc --lang rust --mode adopt
```

Your code and folders stay where they are. The coach merges its sections into any `AGENTS.md`, `CLAUDE.md`, `.gitignore` or `.claude/settings.json` you have, keeping your content. Then tell your agent *"map my AoC layout"*: the coach records where your days live, so old-school mode protects the right files, and reads a few past solutions to gauge your experience.

## Plugin mode and vendor mode

| | Plugin mode (default) | Vendor mode (`--install vendor`) |
|---|---|---|
| The coach's code | a Claude Code plugin, Codex plugin or Pi package, enabled for this repo | copied into the repo |
| Your repo holds | your data and a few stubs (about 15 files) | everything (about 60 files) |
| Updates | through your harness (below) | `python3 .coach/bin/coach.py update` |
| Outside the repo | Claude Code and Codex record the marketplace in your user config | nothing |
| Works with | Claude Code, Codex, Pi | also Cursor, Copilot and any agent that reads `AGENTS.md` |

To switch, run the installer again with the other `--install` value. It removes the files the old mode managed and keeps any you edited.

## First run, per harness

| Harness | First run | Updates (plugin mode) |
|---|---|---|
| Claude Code | run `claude` in the repo and trust the folder | automatic, or `claude plugin update aoc-coach@aoc-coach` |
| Pi | run `pi` in the repo and trust the project | `pi update --extensions` |
| Codex | trust the folder, then approve the hooks once with `/hooks` | `codex plugin marketplace upgrade aoc-coach` |
| Others | vendor mode: they read `AGENTS.md` and `.agents/skills/` | `python3 .coach/bin/coach.py update` |

In other agents, old-school mode works through instructions, and you run coach commands with `python3 .coach/bin/coach.py`.

## All options

| Option | Meaning |
|---|---|
| `--target DIR` | the AoC repo to set up (default: the current folder) |
| `--lang` | `go` · `kotlin` · `rust` · `typescript` · `python` |
| `--mode` | `fresh` scaffolds a new repo; `adopt` keeps your existing layout. Detected from the folder when left out. |
| `--install` | `plugin` (default) or `vendor` |
| `--harness` | any of `claude,pi,codex` (default: all three) |
| `--theme` | `terminal` (default) · `blueprint` · `editorial` |
| `--global-profile` | keep your algorithm knowledge in `~/.config/aoc-coach/` and share it across language repos |
| `--no-setup` | skip the pack's setup commands (`gradle wrapper`, `bun install`, `uv sync`, …) |
| `--yes` | accept the defaults and ask nothing |

Run the command with no options (`curl … | sh`) and the installer asks for each value.

## Removing it

- **Plugin mode:** in the repo, run `claude plugin uninstall aoc-coach@aoc-coach --scope local`, `codex plugin remove aoc-coach@aoc-coach` and `pi remove -l git:github.com/sina96/aoc-harness-base`. To drop the user-level marketplace records too: `claude plugin marketplace remove aoc-coach` and `codex plugin marketplace remove aoc-coach`.
- **Repo files:** commit before installing, and removing is a revert of that commit. Otherwise delete `.coach/` and the marked `aoc-coach` sections in `AGENTS.md`, `CLAUDE.md`, `.gitignore` and `.codex/config.toml`, plus the coach's entries in `.claude/settings.json`, `.codex/hooks.json` and `.pi/settings.json`. Vendor mode also added `.agents/skills/coach-*`, `.claude/output-styles/aoc-coach.md`, `.claude/agents/coach-reviewer.md`, `.claude/skills`, `.pi/extensions/coach.ts` and `.pi/prompts/`.

## Other ways in

- **A pinned version:** put `AOC_COACH_REF=v0.1.0` in front of `sh`.
- **Reading it first:** download `install.sh`, read it, then run `sh install.sh --target … --lang …`.
- **From a clone:** `git clone https://github.com/sina96/aoc-harness-base` and run `./install.sh`. This suits people who want to change the packs or contribute.
- **From your agent:** ask it to *"install AoC Coach from github.com/sina96/aoc-harness-base into this repo"*, and the `coach-setup` skill runs the installer.
