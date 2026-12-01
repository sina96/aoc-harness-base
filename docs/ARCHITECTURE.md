# How AoC Coach is built

What the installer puts in your repo, how each harness is supported, and how to extend it. The reasoning behind each decision is in [DESIGN.md](DESIGN.md), and the background research is in [research/](research/).

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-install.png" alt="What gets installed: install.sh sets up AGENTS.md, .coach and harness settings, with the coach as a plugin for Claude Code, Pi and Codex or copied in for other agents" width="760"></p>

## Two ways to install

Plugin mode (default) and vendor mode are compared in [INSTALL.md](INSTALL.md#plugin-mode-and-vendor-mode). This page covers what each one puts where.

## What gets installed (plugin mode)

```
your-aoc-repo/
├── AGENTS.md, CLAUDE.md          # short managed stubs (your own text stays)
├── .claude/settings.json         # status line + two deny rules
├── .claude/settings.local.json   # enables the plugin here (gitignored)
├── .codex/config.toml, hooks.json# enables the plugin here; hooks call the launchers
├── .pi/settings.json             # the Pi package, installed for this project
├── .coach/
│   ├── config.toml               # your settings              (committed)
│   ├── concepts.md               # your concept log           (committed)
│   ├── profile.md                # your self-assessment       (gitignored)
│   ├── state.json                # mode, current day, hints   (gitignored)
│   ├── policy.json               # which files old-school protects
│   ├── bin/                      # launchers that run the plugin's scripts
│   └── docs/ pack/ lib/          # mirrored from the plugin at each session (gitignored)
├── notes/                        # optional per-day notes     (commit is your choice)
└── inputs/                       # puzzle inputs + examples   (gitignored)
```

The plugin carries the code: skills, hooks, scripts, language packs and report templates. Each session start mirrors the docs, your language pack and the report kit into `.coach/`, so the skills read the same paths in both modes and pick up plugin updates. In vendor mode, `.agents/skills/`, `.coach/bin/` and the rest are real copies, and the full rules sit in `AGENTS.md`.

## The layers

| Layer | Read by | What it holds |
|---|---|---|
| `AGENTS.md` | almost every agent | the coach's rules: tutor first, short answers, hints at the rung you ask for |
| `.agents/skills/coach-*` | Claude Code (via a symlink), Pi, Codex, Cursor, Copilot, … | `coach-setup`, `-onboard`, `-day`, `-hint`, `-viz`, `-test`, `-review`, `-solve`, `-settings` |
| `.coach/bin/*.py` | hooks and skills | the context line, `::` commands, hint tracking, day scaffolding, reports, toolchain doctor, the old-school guard |
| Adapters | one harness each | how that harness gets the rules, the guard and the commands (below) |

## Harness support

| | Claude Code | Pi | Codex | Others |
|---|---|---|---|---|
| Rules + skills | plugin (vendor: `CLAUDE.md` → `@AGENTS.md`, `.claude/skills` symlink) | package (vendor: native) | plugin (vendor: native) | vendor: native |
| Context each turn | `SessionStart` + `UserPromptSubmit` hooks | `before_agent_start` (extension) | `SessionStart` + `UserPromptSubmit` hooks | none |
| `::` / `/coach` commands | yes (hook) | yes (`/coach`, `/hint`, prompts) | yes (hook) | run `coach.py` yourself |
| Old-school guard | `PreToolUse` → `guard.py` | `tool_call` in `coach.ts` | `PreToolUse` → `guard.py` | instructions only |
| Extras | `aoc-coach` output style, status line, read-only reviewer agent | status line | none | none |
| First run | run `claude` | trust the project | trust the folder, approve `/hooks` | nothing extra |

The coach runs only in your AoC repo. In vendor mode the installer writes only inside the repo. In plugin mode, Claude Code and Codex also record the marketplace in your user config, while the plugin itself is enabled per repo. Outside an AoC repo, the coach's hooks exit without doing anything. Each harness keeps its own record of which folders you trust. `coach.py doctor` lists global skills and plugins that also load in your AoC repo. When one clashes with tutoring, such as a skill that pushes the agent to write code, the coach brings it up and, if you agree, switches it off for this repo.

## This repository

```
install.sh, install.py      # installer (from GitHub or a clone; fresh or adopt; plugin or vendor; safe to re-run)
.claude-plugin/             # Claude Code marketplace + plugin manifest
.codex-plugin/, .agents/plugins/   # Codex plugin manifest + marketplace
package.json                # Pi package manifest
core/AGENTS.md              # the rules every harness reads
core/skills/                # the nine coach-* skills
core/coach/                 # bin/ scripts, docs/ladder.md, recap.md and approach.md
core/adapters/              # claude/, codex/, pi/
core/reports/               # HTML templates, renderers, themes, prototypes
packs/                      # go, kotlin, rust, typescript, python (+ SPEC.md)
docs/                       # guide, example prompts, reports, design, research, diagrams
```

## Extending it

- **Add a language:** follow [`packs/SPEC.md`](../packs/SPEC.md). A pack is a `pack.toml`, a few short Markdown notes (primer, idioms, footguns, concepts, viz, standards) and two template folders. An agent can write one from the spec, and the spec ends with a checklist to verify it.
- **Add a harness:** reuse `AGENTS.md` and `.agents/skills/`, then point the harness's pre-tool hook at `.coach/bin/guard.py` (same JSON contract as Claude Code and Codex) and its prompt hook at `coach.py prompt`.
- **Change a README image:** edit the HTML in [`assets/source/`](../assets/source/) (`diagrams.html`, `themes.html`, `tree.html`), run `assets/source/render.sh` (Chrome, plus ffmpeg for the GIF), then `assets/source/publish.sh`. The rendered images live on the `assets` branch, and the README loads them from there, so plugin and installer downloads of `main` stay around 220 KB.
- **Lint this repo:** `uvx ruff check . && uvx ruff format --check .` (config in `pyproject.toml`).
