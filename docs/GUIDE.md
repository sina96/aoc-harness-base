# Guide: working with AoC Coach

How a day goes, what to ask for, the commands you type, every setting, old-school mode and language standards. Example prompts are in [HOWTO.md](HOWTO.md).

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-day.png" alt="A day with the coach: understand, solve (one hint rung if stuck), learn, then what's next" width="760"></p>

---

## First session

Start your agent with `claude "Start AoC Coach"` (or `pi` / `codex` with the same message), or open it and say hi. The coach offers **onboarding**:
- **Fast** (default, about 2 minutes) asks 5 questions, one at a time: what you mainly code in and for how long, how much you've used this language, whether you've done AoC before and which kinds of days slowed you down, whether you've studied algorithms and how fresh they are, and your goal (learn the language / sharpen algorithms / have fun).
- **Custom** also walks through every setting below.

Your answers go into `.coach/profile.md` (gitignored). Unless you're fluent in the language, you also get a 5–8 line *"thinking in <language> for AoC"* primer.

In a new repo, a short **tour** follows: what the installer created, where your first input and example go and how the code reads them, and how to approach a puzzle (before, during, part 2, after). It ends by asking whether the input setup is clear, and goes deeper on what you pick. Its length depends on your profile. Say *"tour"* to see it again.

## Starting a day

Paste the puzzle (or its link) and say something like *"day 7"*. The coach:
1. **creates the day's files** from your language pack, leaving existing files as they are, and walks you through them: what each file is for, what's already wired up, what you fill in, and how to run and test the day;
2. **saves the input and example** you paste into `inputs/` (gitignored), or keeps them in the chat if you prefer. On your first day in a new repo it explains the routine once: where inputs go, which helper reads them, and how the example feeds the tests. In an existing repo it follows your own routine: your way of starting a day, your input folder and your fetch tool;
3. **asks you to explain the puzzle back.** It checks your understanding: misreadings, edge cases, and what the answer has to be. If you skimmed, say *"help me read it"*: you get the rules without the story, the input's shape, the exact question, and the example traced together.
4. **offers a notes file** once your explanation holds up: `notes/<year>/dayDD.md`, started from your own explanation (the puzzle in brief, edge cases), then filled in as the day goes (your approach, the review's points, what you learned). It asks once per day; after that, ask for notes whenever you want them.

## While you work

| You say | You get |
|---|---|
| "how do I split on blank lines in Kotlin?" | a direct answer with a generic example. Language help is always free. |
| "hint" | the next rung up the ladder |
| "just name the technique" | L2 directly |
| "pseudocode" / "TODO comments" | L3 / L4, after you share your current idea |
| "my answer is too high" | bug-hunting questions, then a pointer to the region of the bug |
| "visualize the example" | an inline grid or Mermaid diagram, or an HTML page if you ask |
| "help me test this" | the test ladder: what to test → a skeleton → written tests |
| "solve it" | the last resort: it confirms first, then gives a solution, walkthrough and check question |
| "recap" / "recap grids" | a refresher on a pattern AoC repeats (grids, BFS, Dijkstra, memoization, intervals, cycles, …), with a small warm-up drill. If the coach doesn't know your weaker areas yet, it starts with a two-minute check. Kept generic while a part is unsolved. |

### The hint ladder

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/diagram-ladder.png" alt="The hint ladder: clarify, nudge and technique are always available; pseudocode and skeleton after an attempt; the solution is the last resort" width="760"></p>

- **You climb it.** The coach stays on the rung you asked for. With `stuck_nudge` on, it may offer the next rung, at most once per part.
- **L1 is a conversation.** The coach asks about the puzzle's states, moves and costs until you can name the technique yourself. Open questions like "how should I tackle this?" keep you on L1; ask for the technique by name to move to L2. When you're stuck, it offers a picture of the example.
- **Rungs reset** for each day and part.
- **L4 skeletons** follow your language's idioms and leave every piece of puzzle logic as `TODO(human): <hint>`.
- **Language questions sit outside the ladder.** Syntax, standard library and tooling questions get direct answers.

The full rules are in `.coach/docs/ladder.md` in your repo (source: [`core/coach/docs/ladder.md`](../core/coach/docs/ladder.md)).

## After a solve

You get a one-line offer of a **quick review**: idioms, a language standard, complexity, the concept involved, and the recurring pattern the day used (so you recognise it next time). You can also ask for:
- *"thorough review"*: correctness risks, structure, and a short standards section;
- *"room for improvement"*, optionally with a focus such as performance or readability;
- *"compare with my Go version"*, if you keep repos in several languages.

The coach then **proposes concept-log updates** (`.coach/concepts.md`, e.g. `BFS — learning → known`), and you approve them. A concept counts as *known* after two solves with hints at L1 or below.

When both parts are done, the coach suggests one next step. If the next day is out, that's starting it. If not, it says when it unlocks and offers something that fits your goal: tests for the edge cases, a recap of the day's pattern, a stretch such as a faster version, or a day from an older year.

## Coming back later

Carry on where you are. Skipped days, days you solved on your own and arriving mid-puzzle are all normal. The coach reads your day folders, notes and tests to catch up.

---

## Commands you type

| Claude Code / Codex | Pi | What it does |
|---|---|---|
| `::mode old-school` / `::mode coach` | `/coach mode old-school` | switch mode |
| `::set examples on` | `/coach set examples on` | change a setting |
| `::day 2026 7`, `::part 2` | `/coach day 2026 7` | set the current puzzle |
| `::status` | `/coach status` | show the coach line |
| | `/hint`, `/day`, `/viz`, `/review`, `/tests`, `/solve`, `/onboard` | shortcuts to the skills |

A hook applies these commands, so mode and settings stay in your hands. In harnesses without hooks, run `python3 .coach/bin/coach.py <command>` yourself.

## Settings

They live in `.coach/config.toml`. Change them with `::set <key> <value>` or by editing the file.

| Setting | Default | Meaning |
|---|---|---|
| `examples` | off | add a generic example to explanations |
| `follow_up_questions` | off | end answers with a question |
| `visualize` | offer | offer visualizations when they'd help (`off`, `always`) |
| `post_solve_review` | offer | one-line review offer after a solve |
| `review_depth` | quick | or `thorough` |
| `language_tips` | occasional | point out unidiomatic code while you work (`off`, `always`) |
| `stuck_nudge` | off | the rare "you could ask for the next hint" |
| `tests` | offer | `off` if tests aren't your thing |
| `standards` | light | language standards in reviews: `off` · `light` · `strict` |
| `theme` | terminal | HTML report look: `terminal` · `blueprint` · `editorial` |
| `global_profile` | false | share algorithm knowledge and defaults across language repos via `~/.config/aoc-coach/` |

## Old-school mode

`::mode old-school` is a discipline aid for days you know you'll be tempted:
- the agent **can't edit your puzzle source files** (tests, notes and scaffolding are still fine);
- you **share an attempt or plan** before any puzzle hint;
- the **full solution unlocks only after** you've solved the part.

| Harness | How it's enforced |
|---|---|
| Claude Code | `PreToolUse` hook (`guard.py`) on Edit/Write/Bash |
| Codex | `PreToolUse` hook on `apply_patch`/Bash |
| Pi | `tool_call` guard in `.pi/extensions/coach.ts` |
| Others | instructions only |

Writes through shell commands are caught by a heuristic. Treat the mode as a way to keep yourself honest: a determined agent could get around it.

---

## Language standards

Each language pack has a `standards.md`, built from the official style guides and lint tools:

| Language | Sources | Tools |
|---|---|---|
| Go | Effective Go, Code Review Comments | `go fmt`, `go vet`, optional `staticcheck` |
| Rust | rustfmt style guide, API Guidelines (naming) | `cargo fmt`, `cargo clippy` (+ pedantic at strict) |
| Kotlin | official coding conventions | ktlint (never fails your build) |
| TypeScript | Google TS style guide | Biome, `tsc` |
| Python | PEP 8 | ruff |

The coach uses them in reviews and test help, once you've solved a part. Hints stay about the puzzle. Each file has four sections:
- **Light** (default): what matters even in puzzle code;
- **Strict**: production habits and pedantic lints;
- **Skip for AoC**: production advice that's overkill for a puzzle, which the coach leaves out;
- **Tooling**: the format and lint commands.

**Customizing:**
- `::set standards strict` (or `off`) changes the level.
- **Your own house style:** put a `.coach/standards.md` with the same headings in your repo, and it replaces the pack's.
- **External skill sets** such as [spf13/go-skills](https://github.com/spf13/go-skills) work alongside. Install them yourself and set `standards_source = "go"` in `.coach/config.toml`. The coach consults them at strict level, and its own tutoring rules take priority. This repo leaves them out because they're written for agents that write production code, and they load on every file.

## Advent of Code etiquette

- `inputs/`, examples included, is gitignored, so puzzle text and inputs stay off GitHub.
- You paste the puzzle and input by default. `python3 .coach/bin/fetch.py <year> <day>` fetches your input only when you ask. It uses your session cookie from `~/.adventofcode.session` (or `$ADVENT_OF_CODE_SESSION`), caches forever, and throttles itself. Set `[fetch] user_agent` in `.coach/config.toml` to something that identifies you.
