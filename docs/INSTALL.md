# Installing AoC Coach

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-setup.png" alt="Choose your setup: a new AoC repo or an existing one, in plugin or vendor mode" width="760"></p>

You need Python 3.11 or newer for the coach's scripts, plus the toolchain for your language. The installer downloads itself from GitHub.

There are three ways in: ask your agent (for a new repo or an existing one), or run the installer yourself for a new repo or an existing one. All three end in the same [first session](#your-first-session).

## Ask your agent

Open Claude Code, Codex or Pi and paste the prompt that fits. For an existing AoC repo, open the agent in that repo:

```text
Install AoC Coach into this repo. Follow https://raw.githubusercontent.com/sina96/aoc-harness-base/main/llms.txt
```

For a new AoC repo, from anywhere (the folder is created if it doesn't exist):

```text
Set up a new Go AoC repo in path/to/your-aoc-repo with AoC Coach. Follow https://raw.githubusercontent.com/sina96/aoc-harness-base/main/llms.txt
```

The agent picks the language from your code or asks, detects a new or an existing repo, confirms the choices with you, shows the command and runs it. Restart the agent when it's done, so the coach's hooks and skills load.

## Run the installer: a new AoC repo

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target path/to/your-aoc-repo --lang go
```

Replace `path/to/your-aoc-repo` with your repo's folder, or leave out `--target` to install into the current folder.

The installer creates the folder, scaffolds it from the language pack (for Go, `go.mod` and an input helper), runs the pack's setup command, installs the coach for your harnesses and checks your toolchain. Day files come later, when you start a day with the coach.

## Run the installer: an existing AoC repo

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target path/to/your-aoc-repo --lang rust --mode adopt
```

Commit your work before installing, so the install is one diff you can review or revert. Your code and folders stay where they are. The coach merges its sections into any `AGENTS.md`, `CLAUDE.md`, `.gitignore` or `.claude/settings.json` you have, keeping your content.

In your first session the coach maps where your days live (any layout, including one folder per year), so old-school mode protects the right files, and reads a few past solutions to gauge your experience. You can redo it any time with *"map my AoC layout"*.

## Your first session

| Harness | First run |
|---|---|
| Claude Code | run `claude "Start AoC Coach"` in the repo and trust the folder |
| Pi | run `pi "Start AoC Coach"` in the repo and trust the project |
| Codex | run `codex "Start AoC Coach"`, trust the folder, then approve the hooks once with `/hooks` |
| Others | vendor mode: they read `AGENTS.md` and `.agents/skills/` |

The first message starts the coach (opening the agent and saying hi works too), and it leads:

1. **Existing repos:** it maps your layout and your routine (how you start a day, where inputs go and how your code reads them, how you fetch them, how you run and test) and asks you to confirm it.
2. **Onboarding:** five questions, one at a time, about what you mainly code in, how much you've used this language, your AoC history, how fresh your algorithms are and your goal (about two minutes, skippable). Say *"custom onboarding"* to go through every setting instead.
3. **Primer:** a few lines on thinking in your language for puzzles, unless you're fluent.
4. **Tour (new repos):** what's in the repo, where your first input goes and how it's read, and how to approach a puzzle.

The coach says when setup is done. Then paste a puzzle and say *"day 1"*. To check your setup any time, run `python3 .coach/bin/coach.py doctor`.

## Plugin mode and vendor mode

| | Plugin mode (default) | Vendor mode (`--install vendor`) |
|---|---|---|
| The coach's code | a Claude Code plugin, Codex plugin or Pi package, enabled for this repo | copied into the repo |
| Your repo holds | your data and a few stubs (about 15 files) | everything (about 60 files) |
| Updates | through your harness (below) | `python3 .coach/bin/coach.py update` |
| Outside the repo | Claude Code and Codex record the marketplace in your user config | nothing |
| Works with | Claude Code, Codex, Pi | also Cursor, Copilot and any agent that reads `AGENTS.md` |

To switch, run the installer again with the other `--install` value. It removes the files the old mode managed and keeps any you edited.

## Updates

| Harness | Plugin mode | Vendor mode |
|---|---|---|
| Claude Code | automatic, or `claude plugin update aoc-coach@aoc-coach` | `python3 .coach/bin/coach.py update` |
| Pi | `pi update --extensions` | same |
| Codex | `codex plugin marketplace upgrade aoc-coach` | same |

In other agents, old-school mode works through instructions, and you run coach commands with `python3 .coach/bin/coach.py`.

## All options

| Option | Meaning |
|---|---|
| `--target DIR` | the AoC repo to set up (default: the current folder) |
| `--lang` | `go` · `kotlin` · `rust` · `typescript` · `python` |
| `--mode` | `fresh` scaffolds a new repo; `adopt` keeps your existing layout. Detected from the folder when left out. |
| `--git` / `--no-git` | fresh mode: create a git repository in the target (default: yes; skipped when the folder is already in one) |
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
