# Build status (2026-11-28)

**v0.1.0 is complete and ready to dogfood.**

## Verified
- **All 5 packs** (Go, Kotlin, Rust, TypeScript, Python): install, then `new-day`, then the real test and run commands, then the toolchain check.
- **Installer**: fresh and adopt modes; update re-runs without duplicating blocks; edited managed files are backed up as `*.coach-bak`; existing Claude, Codex and `.gitignore` settings are merged and kept.
- **Guard decisions are identical** in Python (`guard.py`) and Pi TS (`coach.ts`).
- **Live in Claude Code** (headless): `::mode old-school` is applied by the hook; in old-school mode the agent couldn't edit `main.go` even with Edit, Write and Bash allowed.
- **Live in Pi** (headless): the coach line is injected into the system prompt; the edit to `main.go` was blocked with the coach's reason.
- **HTML**: day and progress pages render in all 3 themes (previews in `core/reports/prototypes/index.html`).

## Added after v0.1.0
- `docs/HOWTO.md`: example prompts for every stage (also installed as `.coach/docs/HOWTO.md`).
- **Language standards** for all 5 packs (`standards.md`, the `standards` setting, review and test wiring) with tooling: ktlint, Biome, pedantic clippy, strict ruff. Verified that every pack's fresh day is formatter-clean and lint-clean (Rust is pending a local `rustup component add rustfmt clippy`).

## Added: distribution
- `install.sh` runs straight from GitHub (`curl … | sh`, tarball download with caching, terminal prompts work when piped) and records its source. `coach.py update` re-installs from it in vendor mode.
- **Plugin mode (default):** a Claude Code plugin + marketplace, a Codex plugin + marketplace and a Pi package, all from this repo. Tested with isolated config folders:
  - all three install commands work;
  - Codex is kept off at user level and on in the repo;
  - the repo shrinks to about 15 files;
  - launchers, mirroring, the guard and `::` commands work;
  - hooks stay silent outside AoC repos;
  - switching between vendor and plugin mode works both ways.
- **Live:** the Pi package works (coach line injected, guard blocks edits). Claude Code needs a live session, because the isolated config has no login. `claude plugin details` shows 9 skills and 3 hooks, but the reviewer agent isn't counted (still to check).

## Added: guided first session
- The installer records `fresh` or `adopt` in `.coach/manifest.json` (re-installs keep the first value).
- The session-start context tells the agent to map an adopted repo's layout before onboarding, until `[layout] mapped = true`. It then runs onboarding while there is no profile.
- README, INSTALL.md and llms.txt describe the same three ways in (ask your agent, new repo, existing repo) and the same first session.

## Added: guided discovery (2026-12-14)
- L1 is a guided discovery: questions about state, move, cost, goal and size (`approach.md`, *Finding the algorithm*) until the learner names the technique. Open approach questions stay on L1.
- Onboarding asks a fifth question, about algorithm background and freshness, saved as `cs:` in the profile; it sets the pace of the discovery.
- `coach-viz` has *Pictures for discovery*: the example's state tree below L2, the technique on a tiny graph from L2.
- Prompted by Day 5 of 2026 in `aoc-go`, where the coach named BFS when the learner asked "how should we tackle this?".

## Not yet verified
- **Live in Codex.** Project hooks need a one-time interactive `/hooks` approval. Check:
  - `::mode old-school` changes `.coach/state.json`;
  - the agent's edit of a day file is denied;
  - the coach line arrives in context.

## Ideas for after dogfooding
- Playback viewer (step-by-step frames), an MCP server, a Claude mod UI via `--plugin-dir`, and adapters for more harnesses.

## Before publishing
1. Done: the owner `sina96` is set in `install.sh`, the README, docs, setup skill, plugin manifests and the fetch User-Agent.
2. Push `main`, then run `assets/source/publish.sh` to create the `assets` branch with the README images.
3. Test a live Claude Code session in plugin mode, including whether `coach-reviewer` shows up in `/agents`.
