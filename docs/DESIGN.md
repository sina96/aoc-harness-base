# AoC Harness Base — Design

> Status: **draft for confirmation** (2026-11-28). Decisions come from the grilling session; the evidence is in `docs/research/01–05`.
> Names: the repo is **`aoc-harness-base`**. Its agent-facing side is **AoC Coach**: skills `coach-*`, state in `.coach/`.

## 1. Purpose

AoC Coach turns any coding agent into a **tutor for Advent of Code**, not a solver. People use AoC to learn a language, try a new one, or challenge themselves, so the coach protects the learning. It helps you understand, break down, visualize and review. It writes code only when you ask, and a full solution comes last.

Why tutor-first:
- AoC's own About page answers "Should I use AI to solve AoC puzzles?" with *No*.
- Unrestricted AI help measurably hurts learning; tutor-style help doesn't (PNAS 2025; Anthropic 2026). See `research/02`.

### Principles
1. **The learner drives.** The agent never moves up the hint ladder on its own. Being stuck is part of the experience.
2. **Short by default.** Medium-short answers. Examples, follow-up questions and similar extras are **toggles, off by default**.
3. **The repo is the truth; state is only a cache.** Skipped days, days solved without the agent, and arriving mid-puzzle are all normal. Nothing breaks and nothing nags.
4. **Project-local first.** Nothing global is required, and nothing leaks into unrelated sessions. Global setup is opt-in.
5. **Portable core, thin per-harness specializations.** Write each thing once.
6. **Respect AoC.** Puzzle text and inputs (examples included) are never committed. Fetch each input once, cache it, and send a descriptive User-Agent.

## 2. Two ways to use it

| Mode | For whom | What happens |
|---|---|---|
| **Setup** | Starting fresh, or adding a language | Checks the toolchain → scaffolds a repo for that language (spanning years) → installs the coach → fast onboarding |
| **Coach only** | Already has a repo or code, or arrives mid-puzzle with a question | Installs the coach → **detects the existing layout** (records it in `.coach/config.toml`, never restructures) → light pass over past years to gauge experience → help right away |

Both run through the same installer and the `coach-setup` skill. A user can adopt the coach at any time.

## 3. Repositories

### 3.1 Base (this repo)
```
aoc-harness-base/
├── README.md                 # quickstart (interactive + non-interactive), "how to work with the coach"
├── install.sh                # interactive by default; flags for non-interactive use
├── docs/DESIGN.md, docs/research/
├── core/
│   ├── AGENTS.md             # canonical coach rules (template)
│   ├── skills/coach-*/       # Agent Skills (SKILL.md), portable
│   ├── coach/                # template for .coach/: bin/ (coachlib.py, coach.py, guard.py, fetch.py) and docs/ladder.md
│   ├── adapters/
│   │   ├── claude/           # CLAUDE.md, .claude/settings.json, output-styles/, agents/, statusline
│   │   ├── codex/            # .codex/config.toml, hooks.json, agents/
│   │   └── pi/               # .pi/extensions/coach.ts, .pi/prompts/
│   └── reports/              # HTML templates + design system (CSS/JS), theme override hook
└── packs/
    ├── go/  kotlin/  rust/  typescript/  python/
    └── SPEC.md               # how to write a new language pack
```

### 3.2 Solution repos: **one per language, spanning years**
A fresh setup puts shared helpers at the repo level and each year in its own folder. An adopted repo keeps its layout, and old year folders are left alone.
```
aoc-rust/
├── AGENTS.md  CLAUDE.md            # CLAUDE.md = "@AGENTS.md" + Claude-only notes
├── .agents/skills/coach-*/         # Pi + Codex read this natively
├── .claude/ (skills -> ../.agents/skills, settings.json, output-styles, agents)
├── .codex/  .pi/
├── .coach/
│   ├── config.toml       # committed: settings/toggles, detected layout, language, managed-files manifest
│   ├── concepts.md       # committed: unseen / learning / known
│   ├── journal/          # committed if opted in (asked at onboarding)
│   ├── notes/            # optional per-day spec files; commit is the user's choice
│   ├── profile.md        # gitignored: self-assessment
│   ├── state.json        # gitignored: mode, current day/part, hint level per day
│   ├── policy.json       # protected globs for this layout
│   ├── bin/              # coach.py, guard.py, fetch.py, coachlib.py (Python 3.11+ stdlib)
│   └── reports/          # gitignored by default: generated HTML
├── inputs/               # gitignored: YYYY/dayNN.txt, YYYY/dayNN.example.txt
├── src/ or 2026/ …       # the learner's code; layout per pack or detected
```

Day count is never hard-coded: 2015–2024 had 25 days, 2025 onward has 12.

## 4. Learner model and onboarding

**Fast onboarding (default, about 2 minutes), 4 questions:**
1. **Language level**, asked as behaviour ("could you read a file and split lines without looking it up?").
2. **Algorithm familiarity**, asked as recognition ("do *BFS*, *memoization*, *Dijkstra* mean something to you?").
3. **Done AoC before?** (you know how to read these puzzles)
4. **Goal**: learn the language / sharpen algorithms / have fun.

Everything else gets defaults. Then a **5–8 line "thinking in <language> for AoC" primer**, adapted to level and skipped if the level is high.

**Custom onboarding** also walks through: toggles, review depth, old-school mode, whether to commit the journal and notes, global profile opt-in, and global-skill collision handling.

**Split profile:**
- Per repo (default): language level and goal, the language's concept log, journal.
- Optional global `~/.config/aoc-coach/profile.md`: algorithm knowledge, default toggles, list of language repos. It's a plain data file read only by coach skills, so it can't affect other sessions. New repos can import it.

**Concept log:** a concept becomes **known** after two solves with at most a nudge. The agent **proposes** updates and you approve them. Evidence comes only from sessions where the agent helped, or when you ask for a review (e.g. "review day 6").

## 5. A day with the coach

1. **Start** (`coach-day`): take the pasted puzzle link, text or input (fetch only on request); create the day's files from the pack template; offer `notes/dayNN.md` (*My understanding / Approach / Edge cases / What I learned*), and offer a short interview if you're unsure what to write.
2. **No summary first.** You read the puzzle and explain it back. The agent checks your understanding (misreadings, missed edge cases). A breakdown, summary or visualization is available whenever you ask.
3. **You work.** The agent answers what you ask, at the level you ask.
4. **After solving**: a one-line offer of a review (if `post_solve_review` is on).

Coming back after a gap: the agent looks at the repo (days present, tests, notes, git log) and picks up from there. No "you skipped day 6".

## 6. Ladders

### 6.1 Puzzle ladder (`coach-hint`): gated
| Level | What you get |
|---|---|
| L0 | Clarify: restate, check understanding, point out edge cases |
| L1 | Guided discovery: questions that lead you to name the technique yourself, paced to how fresh your algorithms are |
| L2 | Name the technique ("this is a shortest path on a weighted grid") |
| L3 | Subgoal pseudocode, or shuffled steps to put in order *(requires an attempt or plan first)* |
| L4 | Skeleton in the target language with `TODO(human)` holes for all puzzle logic |
| L5 | Full solution plus walkthrough plus a check question (`coach-solve`). **Last resort: explicit request plus confirmation** |

You escalate. The agent may say it once, rarely ("you could ask for L2 now"), and only if `stuck_nudge` is on (default off). Per-day hint usage is stored in `state.json` and starts fresh each day.

### 6.2 Language track: free
Syntax and standard-library questions get answered directly with **generic** examples (not ones from the puzzle). High-level hints don't help with syntax.

### 6.3 Test ladder (`coach-test`): looser
T0 what's worth testing → T1 test names, cases and skeleton → T2 the agent writes the tests and explains them. Every level is available right away, and test files stay editable by the agent even in old-school mode. If you say you don't care about tests, the agent remembers (`tests = "off"`) and stops offering.

## 7. Old-school mode

A discipline aid you turn on yourself (onboarding mentions it once; the agent never suggests it). It keeps you honest and leaves room for leniency. It isn't a security boundary.

When on:
- The agent can't edit solution source files (tests, scaffolding, notes and reports are fine).
- L5 is disabled for a day until that part is solved.
- An attempt or plan is required before any puzzle hint. The language track stays free.

Enforcement per harness:
| | Mode-aware blocking | Shell-write blocking | Switch |
|---|---|---|---|
| Claude Code | `PreToolUse` hook → `guard.py` | Heuristic in `guard.py` (optional: sandbox `denyWrite`) | `::mode old-school` |
| Codex | `PreToolUse` hook (`apply_patch` and `Bash`) → `guard.py` | Heuristic in `guard.py` | `::mode old-school` |
| Pi | `tool_call` in `coach.ts` (same rules as `guard.py`) | Heuristic in `coach.ts` | `/coach mode old-school` |

Always, in every mode: the agent can't write `.coach/state.json` or `inputs/**`.

## 8. Settings (toggles)

Stored in `.coach/config.toml`; optional global defaults; quick per-session override (`::set examples on`, or the `coach-settings` skill).

| Toggle | Default |
|---|---|
| `examples` | off |
| `follow_up_questions` | off |
| `visualize` | offer occasionally |
| `post_solve_review` | offer (one line) |
| `review_depth` | `quick` (`thorough` on request) |
| `language_tips` | occasionally |
| `stuck_nudge` | off |
| `tests` | offer |
| `mode` | `coach` (`old-school` opt-in) |

## 9. Skills (portable, `.agents/skills/`)

| Skill | Purpose |
|---|---|
| `coach-setup` | Scaffold a new language repo, or adopt an existing one; toolchain check; global-collision check |
| `coach-onboard` | Fast or custom onboarding, primer |
| `coach-day` | Start or resume a day, fetch or paste input, check understanding, breakdown on request, notes and interview |
| `coach-hint` | The puzzle ladder L0–L4 plus the language track |
| `coach-viz` | The agent draws: ASCII/ANSI grids, Mermaid, Markdown tables; HTML day page and progress page |
| `coach-test` | Test ladder |
| `coach-review` | Quick or thorough review, room for improvement, idioms, complexity, concept-log proposals; optional `/compare` with another language repo |
| `coach-solve` | L5, last resort: confirmation, then solution plus walkthrough |
| `coach-settings` | Toggles, mode, global opt-in |

`AGENTS.md` stays short (role, principles, ladder summary, AoC rules); the details live in skills, which load progressively.

## 10. Visualization and HTML reports

- **Inline:** ASCII/ANSI grids, Mermaid (graphs, state machines, recursion), Markdown tables. Always drawn from the **example** input.
- **HTML, both on request, supported from day 1:**
  - **Day breakdown page**: puzzle structure, visuals of the example, your notes, hints used.
  - **Progress page**: days, parts, hint levels, concepts learned, years; across languages if the global profile is opted in. It's meant as a page you can share.
  - *Later, on request*: step-by-step playback viewer (shared JSON frame format).
- **Architecture:** fixed templates plus one design system in `core/reports/`. The agent writes only a small **data file** (JSON/MD) and the template renders it. Pages are self-contained and offline (no CDN). Users can override the theme and templates.
- **Themes:** all three prototypes ship. **Modern terminal is the default**; Blueprint and Editorial are alternatives (`::set theme …`), plus a user `.coach/theme.css`. None imitates the AoC site. Previews: `core/reports/prototypes/index.html`.

## 11. Language packs

The pack format is in `packs/SPEC.md`. Rust tests live in `src/bin/tests/yYYYYdDD.rs` (pulled in with `#[path]`), so they stay editable in old-school mode.

**Standards** (`packs/<lang>/standards.md`; research in `docs/research/06–07`): four sections, Light / Strict / Skip for AoC / Tooling. Setting `standards = off | light | strict` (default **light**). A learner's `.coach/standards.md` replaces the pack's. An optional `standards_source` (e.g. spf13/go-skills) is consulted at strict only, and the coach's rules come first. Standards are applied **only in post-solve reviews and test help, never in hints**. The tooling gives the objective signal: `go fmt`/`go vet` (+ optional staticcheck), `cargo fmt`/`clippy` (+ pedantic `lint_strict`), ktlint (Gradle plugin, never fails the build), Biome, ruff. Every pack's fresh day passes its own `format` and `lint` unchanged.


v1 packs: **Go, Kotlin, Rust, TypeScript, Python**. Default toolchains (the coach adapts to what the user already uses):

| Language | Toolchain | Tests |
|---|---|---|
| Go | `go` modules (≥1.24 for `b.Loop`) | table tests, `go test` |
| Kotlin | Gradle (Kotlin DSL + wrapper), JDK 25 recommended, any 17+ | kotlin.test + JUnit |
| Rust | cargo, edition 2024 | `#[test]` |
| TypeScript | **bun** (pnpm alternative) | `bun test` |
| Python | **uv** | pytest |

Each `packs/<lang>/` contains:
- `pack.toml`: minimum versions, toolchain check and install hints, input paths, and the same commands everywhere: `init`, `new_day`, `run`, `test`, `bench`, `lint`.
- `templates/repo/` and `templates/day/`: every day template includes a test reading the example from `inputs/`.
- `primer.md`, `concepts.md`, `idioms.md`, `footguns.md` (Go map order, Kotlin `Int` overflow, Rust debug overflow panics…), `viz.md`.

`packs/SPEC.md` documents the format so an agent can generate new packs.

## 12. Harness support

**Portable core, read by nearly every harness:** `AGENTS.md` and `.agents/skills/`. Claude Code needs `CLAUDE.md` (`@AGENTS.md`) and a `.claude/skills` symlink.

**First-class (tested while dogfooding): Claude Code, Codex, Pi.**
- **Claude Code** (project `.claude/`, no plugin in v1):
  - Hooks: `SessionStart` (profile and state), `UserPromptSubmit` (`::` commands and a one-line context), `PreToolUse` (guard).
  - `permissions.deny` for `inputs/` and `.coach/state.json`.
  - Custom `aoc-coach` output style (Learning-style `TODO(human)`, adapted).
  - Status line (`Day 5 · L2 · coach`); read-only `coach-reviewer` subagent.
- **Codex** (project `.codex/`, needs folder trust plus a one-time `/hooks` approval):
  - `hooks.json` (same JSON shape as Claude), `developer_instructions`.
  - No permission profile: a read-only `.coach/` would stop the agent recording hints through `coach.py`. The hook does the guarding. A profile is possible later as optional hardening for solution files only.
  - Read-only reviewer agent. No slash commands, so it uses `::` prefixes.
  - Never set `sandbox_mode`, which disables profiles.
- **Pi** (project `.pi/`, needs trust):
  - `extensions/coach.ts`: guard inline in TS reading the same `policy.json`, profile and state injection, `setStatus`, `/coach` and `/hint` commands. (No tool removal: tests must stay editable in old-school mode.)
  - `prompts/` for simple commands.

**Others** (Cursor, Copilot, Gemini/Antigravity, OpenCode…): core only, best-effort; adapters welcome as contributions against `guard.py`.

**Shared runtime:** Python 3.11+ stdlib scripts in `.coach/bin/`: `coach.py` (context line, `::` commands, status line, hints, new-day, reports, doctor), `guard.py` (Claude Code and Codex hooks), `fetch.py`. Pi implements the same guard rules inline in TypeScript and calls `coach.py` for everything else. If Python is missing, old-school mode falls back to instructions only.

## 13. Global setup and leakage

- The toolkit writes only inside the repo, except the trust records each harness keeps itself.
- `coach-setup` checks global skills, plugins and hooks. **It asks only when there's a real collision** (e.g. a global skill that pushes toward writing code, like `tdd`/`prototype`). If you agree, it disables them **per repo**, in gitignored local files (`.claude/settings.local.json`, Codex `[[skills.config]]`, `pi config --local`). Otherwise it leaves things alone. Useful global skills (e.g. grilling) stay.
- Global install (skills or plugin) is an opt-in offered by setup.

## 14. Install and update

**Distribution (added during the build, see `docs/research/08–09`):** one repo serves as a Claude Code marketplace (`.claude-plugin/`), a Codex marketplace (`.agents/plugins/` + `.codex-plugin/`) and a Pi package (`package.json`). The default `--install plugin` keeps the code in the plugin and only data and stubs in the learner's repo, enabled per repo: Claude `--scope local`, Codex off at user level and on in the repo's `.codex/config.toml`, Pi `pi install -l`. A launcher in `.coach/bin/` finds the engine, and each session start mirrors docs, pack and report kit into `.coach/`. `--install vendor` keeps the original copy-in mode. `install.sh` also runs straight from GitHub (`curl … | sh`).


- `install.sh [--target DIR] [--lang LANG] [--mode setup|coach] [--harness claude,codex,pi] [--yes]`: interactive when flags are missing.
- Alternatively, tell any agent "install AoC Coach from <repo URL> into this repo" and `coach-setup` does it.
- **Update** re-runs install. It replaces only the files in the managed manifest and never touches `.coach/` data or the learner's code.
- No npm or cargo package for now.

## 15. AoC compliance
- **Default: the user pastes** the puzzle link or text, or the input, into the chat or a Markdown file. The agent fetches only when explicitly asked.
- `inputs/` (including examples) is gitignored by setup. Puzzle text is never saved to the repo.
- `fetch.py` (only on request): session cookie from `ADVENT_OF_CODE_SESSION` or `~/.adventofcode.session` (never in the repo, never in the prompt), cached permanently, rate-limited, User-Agent naming the tool and the repo URL.
- Exact automation rules still need checking against the primary source (`research/03` flags this).

## 16. Scope

**Build everything now, then iterate while dogfooding.** No phases.
- Core: `AGENTS.md`, 9 skills, `.coach/` with its Python bin, fast and custom onboarding, `/compare`.
- Installer, interactive and non-interactive.
- Packs: all five complete. Dogfooding order: **Go → Kotlin → Rust** (TS and Python ship too).
- Adapters: **Claude Code, Pi, Codex**, all three now.
- Visualization: inline, plus HTML day and progress pages on the chosen design.
- README: quickstart and "how to work with the coach" (start, resume, ask, escalate).
- The base never creates solution repos by itself. The user runs setup when they want.

**Later, only if asked:** playback viewer, MCP server, Claude mod UI via `--plugin-dir`, other harness adapters.

## 17. To verify during the build
- Live run in Codex: the hook JSON shape (tested offline against Claude's contract only).
- Live run in Pi: `before_agent_start` → `systemPromptOptions.sections` injection.
- AoC automation rules from the primary source (only matters for on-request fetching).
- Toolchain minimums: the setup checks what's installed on the user's machine.
- Pi `pi config --local` resource-disable syntax.
