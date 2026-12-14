<div align="center">

# AoC Harness Base

### AoC Coach, inside your agent harness

AoC Coach turns Claude Code, Pi, Codex or any agent that reads `AGENTS.md` into an Advent of Code tutor.<br>
It checks how you read the puzzle, gives one hint at a time, draws the example and reviews your code. You write the solution.

[![License: MIT](https://img.shields.io/badge/license-MIT-8ab4ff)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-8ab4ff)
![Languages](https://img.shields.io/badge/packs-Go%20·%20Kotlin%20·%20Rust%20·%20TypeScript%20·%20Python-f5a97f)
![Harnesses](https://img.shields.io/badge/harnesses-Claude%20Code%20·%20Pi%20·%20Codex-9bdbb4)

[Getting started](#getting-started) · [Install](docs/INSTALL.md) · [Example prompts](docs/HOWTO.md) · [Guide](docs/GUIDE.md) · [Reports](docs/REPORTS.md) · [How it's built](docs/ARCHITECTURE.md)

<br>

<img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/tree.gif" alt="BFS, DFS and Dijkstra each search a Christmas-tree grid from the trunk to the star" width="860">

<sub>BFS, DFS and Dijkstra climbing to the star. The coach draws your puzzle's example in the same spirit.</sub>

</div>

---

## Why a coach

People come to Advent of Code to learn a language or practise algorithms, and Advent of Code's FAQ asks them not to let AI solve the puzzles. AoC Coach keeps your agent in a tutoring role: help with reading the puzzle and with the language comes straight away, hints about the solution come one rung at a time when you ask, and a full solution sits behind a confirmation as the last resort.

| Feature | What it does |
|---|---|
| **Hints on request** | A ladder from *clarify* to *nudge*, *technique*, *pseudocode* and *skeleton*. At the nudge rung the coach asks questions until you name the technique yourself, and draws the example when you're stuck. |
| **Pitched to your level** | A two-minute onboarding in your first session records your language level, the algorithms you know, how fresh they are and your goal. |
| **Old-school mode** | Blocks the agent from editing your puzzle files until you've solved the part. |
| **Reviews after the solve** | Idioms, language standards and complexity, plus a concept log you approve. |
| **Recaps** | Refreshers on the patterns AoC repeats (grids, BFS, Dijkstra, memoization, intervals, cycles), starting with your weaker areas. |
| **Visual breakdowns** | Text grids and diagrams in the chat, HTML day and progress pages in three themes. |
| **Five language packs** | Go, Kotlin, Rust, TypeScript and Python, each with tests, lint and a primer. |

---

## Getting started

**You need:** Python 3.11 or newer, the toolchain for your language (see [Languages](#languages)), and Claude Code, Codex or Pi. Any agent that reads `AGENTS.md` also works in [vendor mode](docs/INSTALL.md#plugin-mode-and-vendor-mode).

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-setup.png" alt="Choose your setup: a new AoC repo or an existing one, in plugin or vendor mode" width="760"></p>

Ask your agent, or run the installer yourself. Either way works for a new repo or an existing one, takes a minute and leaves one reviewable change in your repo.

### 1. Ask your agent (easiest)

Open your agent and paste the prompt that fits. For an existing AoC repo, open the agent in that repo:

```text
Install AoC Coach into this repo. Follow https://raw.githubusercontent.com/sina96/aoc-harness-base/main/llms.txt
```

For a new AoC repo, from anywhere:

```text
Set up a new Go AoC repo in path/to/your-aoc-repo with AoC Coach. Follow https://raw.githubusercontent.com/sina96/aoc-harness-base/main/llms.txt
```

The agent reads your repo, suggests the language and whether it's new or existing, shows you the install command and runs it once you agree. Restart the agent afterwards so the coach loads.

### 2. Run the installer: a new AoC repo

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target path/to/your-aoc-repo --lang go
```

Replace `path/to/your-aoc-repo` with your repo's folder, or leave out `--target` to install into the current folder.

This creates the folder, scaffolds it for your language (for Go: `go.mod` and an input helper) and checks your toolchain.

### 3. Run the installer: an existing AoC repo

Commit your work first, so the install is one diff you can review or revert. Then:

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target path/to/your-aoc-repo --lang rust --mode adopt
```

Your code and folders stay where they are. Your `AGENTS.md`, `CLAUDE.md`, `.gitignore` and `.claude/settings.json` keep their content; the coach adds a marked section to each.

The installer asks a few questions (harnesses, plugin or vendor). Add `--yes` to accept the defaults: a plugin for Claude Code, Codex and Pi, enabled for that repo only. [INSTALL.md](docs/INSTALL.md) covers every option, vendor mode, updates and removal.

### Your first session

Start your agent in the repo with a first message, for example `claude "Start AoC Coach"` (the same works with `pi` and `codex`). Trust the folder when asked; in Codex, also approve the hooks once with `/hooks`. Opening the agent and saying hi works too. The coach leads the rest:

1. **Existing repo only:** it finds where your past days live, how you start a day, where your inputs go and how you run and test, shows you the mapping and asks you to confirm. From then on it follows your routine, and old-school mode knows which files are yours.
2. **Five questions about you,** one at a time: what you mainly code in, how much you've used this language, your AoC history, whether you've studied algorithms and how fresh they are, and your goal. About two minutes, and you can skip it.
3. **A short primer** on thinking in your language for puzzles, unless you're already fluent.
4. **New repo only, a tour:** what's in the repo, where your first input goes and how it's read, and how to approach a puzzle, in as much detail as your profile calls for.

The coach tells you when setup is done. From then on, paste a puzzle and say *"day 1"*.

---

## Your first day

1. **Start the day.** Paste the puzzle and say *"day 1"*. The coach creates the day's files and walks you through them: what's wired up, what you fill in, and how to run and test. It saves the input and example you paste to the gitignored `inputs/`, or your repo's own input folder in an existing repo.
2. **Read it.** Explain the puzzle back and the coach checks your reading, pointing you to the sentence you missed instead of telling you. Skimmed it? Say *"help me read it"* for the rules without the story, the input's shape, the exact question, and the example traced together. Once your reading holds up, the coach offers to start a short notes file for the day from your explanation, and keeps it filled in as you go.
3. **Solve it.** Write your solution, and ask for a hint when you're stuck. Language questions get direct answers.
4. **Learn from it.** Once a part is solved, take the quick review: idioms, complexity and the recurring pattern the day used. Then approve the concept-log update.
5. **What's next.** When both parts are done, the coach suggests one next step: the next day if it's out, otherwise tests, a recap of the day's pattern, a stretch, or a day from an older year.

Between days, say *"recap"* for a refresher on the patterns Advent of Code repeats every year. If the coach doesn't know your weaker areas yet, it starts with a two-minute check.

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-day.png" alt="A day with the coach: understand, solve (one hint rung if stuck), learn, then what's next" width="760"></p>

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-ladder.png" alt="The hint ladder: clarify, nudge and technique are always available; pseudocode and skeleton after an attempt; the solution is the last resort" width="760"></p>

Type `::mode old-school`, `::set examples on` or `::status` to change how the coach behaves (in Pi: `/coach …`). [HOWTO.md](docs/HOWTO.md) has example prompts, and the [Guide](docs/GUIDE.md) lists every setting.

---

## Reports and themes

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/themes.png" alt="The day breakdown in the terminal, blueprint and editorial themes" width="860"></p>

Ask for an HTML day breakdown or your progress page: single files that open offline, in the terminal, blueprint or editorial theme. [REPORTS.md](docs/REPORTS.md) has the details.

---

## Languages

| Language | Toolchain | Tests | Format and lint |
|---|---|---|---|
| **Go** | `go` modules | `go test` | `go fmt`, `go vet` |
| **Kotlin** | Gradle, JDK 25 | kotlin.test + JUnit 5 | ktlint |
| **Rust** | cargo, edition 2024 | `#[test]` | `cargo fmt`, `clippy` |
| **TypeScript** | bun | `bun test` | Biome, `tsc` |
| **Python** | uv | pytest | ruff |

Each pack works with the version you already have, from a minimum of Go 1.24, JDK 17, Rust 1.85, Bun 1.2 or Python 3.11. The latest stable release is recommended (JDK 25 for Kotlin). To add a language, follow [packs/SPEC.md](packs/SPEC.md).

## Advent of Code etiquette

Puzzle text and inputs stay off GitHub: `inputs/`, examples included, is gitignored. You paste the puzzle by default, and the coach fetches your input only when you ask.

## Documentation

| Document | Contents |
|---|---|
| [INSTALL.md](docs/INSTALL.md) | the three ways in, your first session, plugin and vendor mode, options, updates |
| [HOWTO.md](docs/HOWTO.md) | example prompts for every stage of a day |
| [GUIDE.md](docs/GUIDE.md) | commands, settings, old-school mode, language standards |
| [REPORTS.md](docs/REPORTS.md) | visual breakdowns, HTML pages and themes |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | what gets installed, harness support, extending the coach |
| [DESIGN.md](docs/DESIGN.md) | the design decisions and the reasons for them |
| [llms.txt](llms.txt) | install steps written for AI agents |

MIT licensed. See [LICENSE](LICENSE).
