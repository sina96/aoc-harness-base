<div align="center">

# AoC Harness Base

### AoC Coach, inside your agent harness

AoC Coach turns Claude Code, Pi, Codex or any agent that reads `AGENTS.md` into an Advent of Code tutor.<br>
It checks how you read the puzzle, gives one hint at a time, draws the example and reviews your code. You write the solution.

[![License: MIT](https://img.shields.io/badge/license-MIT-8ab4ff)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-8ab4ff)
![Languages](https://img.shields.io/badge/packs-Go%20·%20Kotlin%20·%20Rust%20·%20TypeScript%20·%20Python-f5a97f)
![Harnesses](https://img.shields.io/badge/harnesses-Claude%20Code%20·%20Pi%20·%20Codex-9bdbb4)

[Quickstart](#quickstart) · [Install](docs/INSTALL.md) · [Example prompts](docs/HOWTO.md) · [Guide](docs/GUIDE.md) · [Reports](docs/REPORTS.md) · [How it's built](docs/ARCHITECTURE.md)

<br>

<img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/tree.gif" alt="BFS, DFS and Dijkstra each search a Christmas-tree grid from the trunk to the star" width="860">

<sub>BFS, DFS and Dijkstra climbing to the star. The coach draws your puzzle's example in the same spirit.</sub>

</div>

---

## Why a coach

People come to Advent of Code to learn a language or practise algorithms, and Advent of Code's FAQ asks them not to let AI solve the puzzles. AoC Coach keeps your agent in a tutoring role: help with reading the puzzle and with the language comes straight away, hints about the solution come one rung at a time when you ask, and a full solution sits behind a confirmation as the last resort.

| Feature | What it does |
|---|---|
| **Hints on request** | A ladder from *clarify* to *nudge*, *technique*, *pseudocode* and *skeleton*. |
| **Pitched to your level** | A two-minute onboarding records your language level, the algorithms you know and your goal. |
| **Old-school mode** | Blocks the agent from editing your puzzle files until you've solved the part. |
| **Reviews after the solve** | Idioms, language standards and complexity, plus a concept log you approve. |
| **Visual breakdowns** | Text grids and diagrams in the chat, HTML day and progress pages in three themes. |
| **Five language packs** | Go, Kotlin, Rust, TypeScript and Python, each with tests, lint and a primer. |

---

## Quickstart

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-setup.png" alt="Choose your setup: a new AoC repo or an existing one, in plugin or vendor mode" width="760"></p>

**A new AoC repo:**

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target ~/code/aoc-go --lang go
```

**An existing AoC repo:**

```sh
curl -fsSL https://raw.githubusercontent.com/sina96/aoc-harness-base/main/install.sh \
  | sh -s -- --target ~/code/aoc --lang rust --mode adopt
```

You need Python 3.11 or newer. By default the coach installs as a plugin for Claude Code, Codex and Pi, enabled for that repo only, and updates through your harness. [INSTALL.md](docs/INSTALL.md) covers vendor mode, every option, reading the script before running it, updating, removing the coach, and the first run in each harness.

---

## Your first day

1. Say hi. The coach offers a four-question onboarding.
2. Paste the puzzle and say *"day 1"*. The coach scaffolds the day and saves the input to the gitignored `inputs/`.
3. Explain the puzzle back. The coach checks your reading.
4. Write your solution, and ask for a hint when you're stuck.
5. Once a part is solved, take the quick review and approve the concept-log update.

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-day.png" alt="A day with the coach: understand, solve (one hint rung if stuck), learn" width="760"></p>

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
| [INSTALL.md](docs/INSTALL.md) | setups, plugin and vendor mode, options, updates, first run per harness |
| [HOWTO.md](docs/HOWTO.md) | example prompts for every stage of a day |
| [GUIDE.md](docs/GUIDE.md) | commands, settings, old-school mode, language standards |
| [REPORTS.md](docs/REPORTS.md) | visual breakdowns, HTML pages and themes |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | what gets installed, harness support, extending the coach |
| [DESIGN.md](docs/DESIGN.md) | the design decisions and the reasons for them |
| [llms.txt](llms.txt) | install steps written for AI agents |

MIT licensed. See [LICENSE](LICENSE).
