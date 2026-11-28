# 06: Go standards and best practices for AoC Coach

Research date: 2026-11-28. Question: should AoC Coach teach language **standards and best practices** (file and package layout, naming, error handling, test style, idiomatic code), and if so, should it build on [spf13/go-skills](https://github.com/spf13/go-skills)?

**Recommendation: adapt.** Write our own short `packs/go/standards.md`, drawn from go-skills and the official Go sources, with links to them. Gate it behind a `standards` toggle (`off | light | strict`, default `light`), and teach it **only in review and test help, never during hints**. Don't vendor go-skills. Document it as an optional install for learners who want it, with a precedence rule so it can't override the tutor persona.

---

## 1. What spf13/go-skills is

Source: https://github.com/spf13/go-skills. I read a shallow clone at commit `383c2f8` (2026-11-14).

| | |
|---|---|
| Author | Steve Francia (spf13), creator of Cobra, Viper and Hugo, and former Go team lead at Google |
| Popularity | about 720 stars and 39 forks. Created 2026-03, still actively maintained. |
| License | **MIT** ([LICENSE](https://github.com/spf13/go-skills/blob/main/LICENSE)). Vendoring and modifying it is allowed if the copyright and permission notice is kept. |
| Format | A Claude Code plugin marketplace (`.claude-plugin/marketplace.json`). Each skill is a directory with a `SKILL.md` (YAML frontmatter `name`, `description`), a `.claude-plugin/plugin.json`, and optional `references/*.md`. |
| Install | Claude Code: `/plugin marketplace add spf13/go-skills` then `/plugin install go@go-skills`. Other agents: `ln -s "$PWD/<skill>" ~/.agents/skills/<skill>` ([README](https://github.com/spf13/go-skills#install)). |
| Size | 7 skills. About 1,900 lines of SKILL.md and 1,100 lines of references, so roughly 3,000 lines of prose. The whole repo is about 10.5k lines, because it includes a Go checker, CI and claim tests. |
| Upkeep | CI checks Go code fences, and a monthly workflow fails when a skill's "current through Go X.Y" claim falls behind the latest release. Content moves fast and tracks Go 1.27. |

### The skills

| Skill | Lines | Relevance to AoC |
|---|---|---|
| [`go`](https://github.com/spf13/go-skills/blob/main/go/SKILL.md): idiomatic Go | 435, plus 9 references (`testing`, `stdlib`, `language`, `generics`, `concurrency`, `http`, `logging`, `experimental`, `version-index`) | **Partly relevant**: the only one that matters here |
| `cobra-viper`: CLI architecture | 497 | None |
| `go-spec-reviewer`: reviews design docs | 124 | None (AoC has no spec), though its philosophy-check table is a nice checklist shape |
| `go-release`: semver, GoReleaser | 284 | None |
| `wails`: desktop apps | 243 | None |
| `fileflow-pathologize`, `afero`: spf13's own libraries | 145 to 190 | None. Some of the catalog promotes the author's libraries. |

### Inside the `go` skill
- **Golden rule:** "Clear is better than clever … When in doubt, delete the abstraction."
- **Version gating:** read the `go` directive in `go.mod` before recommending a feature, and run `go vet` (`stdversion`).
- **Core principles:** a useful zero value, return early, happy path at the left margin.
- **"Necessity ladder"**, seven rungs: does this need to exist → does the codebase have it → does the stdlib (`slices`, `maps`, `cmp`) → does the toolchain → is it already in go.mod → can it be one line → only then the minimum.
- **"Never cut":** the error is still checked and wrapped, and a non-trivial parser still leaves one runnable test behind.
- **Package organization:** flat by default, `main.go` at the root, no `internal/` for apps, domain packages rather than layers, no `utils/`, `helpers/` or `common/`.
- **Interfaces:** discovered, not designed; defined by the consumer; accept interfaces, return structs.
- **Library API design**, concurrency (`errgroup.SetLimit`, `WaitGroup.Go`, goroutine-leak profile), functional options, `new(expr)`.
- **Error handling:** wrap with `%w`, sentinel errors, `errors.Is`, `errors.As`, `errors.AsType`.
- **Testing** (`references/testing.md`): table-driven tests with `t.Run`, `t.Helper()`, fakes over mocks, `testdata/`, **afero for filesystem injection**, **`go-cmp`** over `reflect.DeepEqual`, `go test -race`, `t.Context()`, `b.Loop`.

**How opinionated is it?** Very, and on purpose. The README is a manifesto against "Java patterns in Go syntax" and `golang-standards/project-layout`. Most of its positions are mainstream Go-team views (flat packages, stdlib first, small interfaces). A few are the author's own taste ("channels before mutexes", afero, go-cmp). It is written to steer an **agent that writes production code**: "Write the one line", "Fix the root cause", "Grep every caller".

### Vendor, link or reference?
MIT allows vendoring, but I recommend against it:
1. **Most of it doesn't apply.** About 90% of the text targets services, libraries, CLIs and releases.
2. **It goes stale quickly.** It tracks Go 1.27 with monthly currency checks. A vendored copy would rot, and its 1.26/1.27 idioms (`errors.AsType`, `new(expr)`, generic methods) don't compile on our pack's floor (`go 1.24` in `templates/repo/go.mod`).
3. **It costs context.** The skill fires on *any* `.go` file, which adds 435 lines or more to every solving turn. That goes against our "every line costs context" rule in `packs/SPEC.md`.
4. **It's in the wrong voice.** It tells the agent to write code, and our persona tells it not to.

**Link to it and distill from it.** Restating ideas in our own words needs no license. If we ever quote a passage verbatim, we keep the MIT notice next to it.

---

## 2. Fit for AoC Coach

### What fits well
| go-skills idea | Why it fits AoC |
|---|---|
| Clear is better than clever | This is the main lesson AoC can teach. Puzzle code tempts people into cleverness. |
| Flat by default: one `main.go` per binary | Matches our layout (`2026/day07/main.go`, `package main`) and [go.dev/doc/modules/layout](https://go.dev/doc/modules/layout) "Basic command". |
| No `utils/`, `helpers/` or `common/` | Learners tend to build a `utils` grab-bag by day 10. Our shared package is named `aoc`, which is fine because it's named for its purpose. |
| Necessity ladder, rung 3 (stdlib: `slices`, `maps`, `cmp`, built-in `min`/`max`) | Already the message of our primer and idioms. It gives a name to "you hand-rolled `slices.Sort`". |
| Return early, happy path left | Directly reviewable in a 50-line solution. |
| Interfaces discovered, not designed | The right advice for AoC is "you don't need one". It also helps answer "should I make a `Solver` interface?" |
| Table tests, `t.Run`, `t.Helper`, stdlib `testing` only | Matches our day test template and the `coach-test` skill. |
| Version gating | Protects learners on `go 1.24` from advice that needs 1.26 or 1.27. |
| `range` over int, `any`, `slices.Sorted(maps.Keys(m))` | Modern idioms already in `idioms.md`. |

### What hurts or doesn't apply to puzzle code
| go-skills idea | Problem for AoC |
|---|---|
| "Never cut: the error is still checked and wrapped" | AoC input is trusted, fixed and pasted by the learner. A `mustAtoi` that panics is honest there, and our primer already says so. Wrapping every `Atoi` with `fmt.Errorf("parsing %q: %w")` in a 40-line solution is ceremony. Google also accepts `mustXYZ` helpers, but only at program startup ([Must functions](https://google.github.io/styleguide/go/decisions#must-functions)). Teaching *why* puzzle code differs is the actual lesson. |
| afero / filesystem injection | We read one file in `main`. Injecting an `afero.Fs` would be absurd here. |
| `go-cmp` | A third-party dependency, which our pack rule 6 forbids. `slices.Equal` and `maps.Equal` cover AoC. |
| Domain packages, `internal/`, library API design, functional options, sentinel errors, `errors.As` | Nothing in a one-file `package main` needs them. |
| Concurrency (`errgroup`, goroutine-leak profiles, `-race` as the default loop) | Only appears in rare brute-force stretch goals. |
| 1.26/1.27 features | Don't compile on the pack's 1.24 floor unless the learner raises it. |
| The agent-writes-code voice | Conflicts with the tutor persona. It would steer the agent to "fix" the learner's code. |

### Keeping it tutor-first
Standards are **review material, not solving material**. The learner shouldn't hear "you should wrap that error" while trying to work out BFS. Four rules:
1. **Never in hints.** The ladder is about the puzzle. An L4 skeleton follows the pack's idioms but doesn't lecture.
2. **Show by example in templates.** The day template already models naming, `part1`/`part2` purity, a separate test file and table-test style. Learners copy what they see, so the templates teach standards without any talking.
3. **Teach in review**, after the part is solved. Standards become one category of review findings, ranked by learning value against idioms and complexity. They never come as a rewrite.
4. **Always say why, and whether it applies to puzzle code.** Every standards remark says whether it's "this is how Go code is written everywhere" (gofmt, naming, error strings) or "this matters in production, it's optional here" (wrapping, no panics). That framing is the lesson.

---

## 3. Other authoritative Go sources

| Source | License | Notes |
|---|---|---|
| [Effective Go](https://go.dev/doc/effective_go) | CC BY 4.0 (go.dev content) | Canonical, but written in 2009 and barely updated. Good for naming, `gofmt`, comma-ok, `defer`, zero values. Out of date on modules, generics and iterators. |
| [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments) | CC BY 4.0 | The Go team's review checklist. It's the most review-shaped source, so it's the best fit for coach-review. |
| [Go Test Comments](https://go.dev/wiki/TestComments) | CC BY 4.0 | `got`/`want` order, useful failure messages, `t.Fatal` vs `t.Error`. Ideal for coach-test. |
| [Google Go Style Guide](https://google.github.io/styleguide/go/): [decisions](https://google.github.io/styleguide/go/decisions), [best practices](https://google.github.io/styleguide/go/best-practices) | CC BY 3.0 | The most thorough source. Covers "Must functions", useful test failures, naming without stutter, and doc comments. |
| [Uber Go Style Guide](https://github.com/uber-go/guide/blob/master/style.md) | Apache-2.0 | Strict and production-minded: "Don't Panic", "Exit in Main", handle errors once, reduce nesting, unnecessary `else`, `nil` is a valid slice, field names in struct literals, table tests. |
| [go.dev/doc/modules/layout](https://go.dev/doc/modules/layout) | CC BY 4.0 | Official layout guidance. Its "basic command" and "multiple commands" sections match our layout. |
| [Go Doc Comments](https://go.dev/doc/comment) | CC BY 4.0 | Doc comment format. Only matters for the shared `aoc` package. |

### Which rules actually matter for AoC

**Always: the universal rules.** These apply to all Go, puzzle code included:
- `gofmt` and `go vet` are clean. These aren't up for discussion.
- MixedCaps naming. Initialisms keep their case (`ID`, `URL`). Short local names in small scopes (`p`, `q`, `n`, `dirs`). Receivers are one or two letters, used consistently. ([CRC](https://go.dev/wiki/CodeReviewComments#mixed-caps), [Initialisms](https://go.dev/wiki/CodeReviewComments#initialisms), [Receiver Names](https://go.dev/wiki/CodeReviewComments#receiver-names))
- Return early and keep the happy path unindented. No `else` after `return`. ([CRC Indent Error Flow](https://go.dev/wiki/CodeReviewComments#indent-error-flow), [Uber: Reduce Nesting](https://github.com/uber-go/guide/blob/master/style.md#reduce-nesting))
- Don't ignore an error *silently* with `_` without a reason. Either handle it or name the trade-off with `must`. ([CRC Handle Errors](https://go.dev/wiki/CodeReviewComments#handle-errors))
- Stdlib before hand-rolled code (`slices`, `maps`, `strings.Cut`, `min`/`max`).
- Tests: `got`/`want` order, the failure message names the function and input, table tests with `t.Run`. ([Test Comments](https://go.dev/wiki/TestComments), [Google: useful test failures](https://google.github.io/styleguide/go/decisions#useful-test-failures))
- One package per binary, with no `utils` package. ([layout](https://go.dev/doc/modules/layout))

**Light: pragmatic for puzzles.** Teach these with the "here it's fine" caveat:
- `mustAtoi` and panics on bad input are fine for trusted puzzle input. Know that Uber says ["Don't Panic"](https://github.com/uber-go/guide/blob/master/style.md#dont-panic) and why.
- Package-level `var` for constant tables (`dirs`) is fine. Mutable globals aren't.
- Pure `part1(input string) int` functions with no I/O, so they're testable. This is already in the template.
- Name the types that carry meaning (`type P struct{X, Y int}`, `type state struct{…}`) rather than using `[2]int` everywhere. It's a judgment call.

**Strict: opt-in production style.** For learners using AoC to practise "real" Go:
- `parse(input) (T, error)` with wrapped errors (`fmt.Errorf("line %d: %w", i, err)`). Exit only in `main` ([Uber: Exit in Main](https://github.com/uber-go/guide/blob/master/style.md#exit-in-main)).
- Error strings are lowercase with no trailing punctuation ([CRC Error Strings](https://go.dev/wiki/CodeReviewComments#error-strings)).
- Doc comments on exported identifiers in the shared `aoc` package ([go.dev/doc/comment](https://go.dev/doc/comment)).
- No stutter (`grid.Grid` → `grid.Of`), no `Get` prefix ([Google: naming](https://google.github.io/styleguide/go/decisions#naming)).
- Optional `staticcheck` ([staticcheck.dev](https://staticcheck.dev)), suggested but never installed automatically (pack rule 6).

**Skip for AoC:** `internal/`, domain packages, functional options, interfaces for testability, context threading, sentinel and typed errors, structured logging, afero, go-cmp, `-race` as the default loop.

---

## 4. Proposed design

### 4.1 Where standards live
- **New pack file `packs/<lang>/standards.md`**, optional in `packs/SPEC.md`. Add one line to the file tree: `standards.md  # language conventions for review, by level: always / light / strict`. One file with three headed sections (`## Always`, `## Light`, `## Strict`) is easier to maintain than three files, and the coach reads only the sections up to the current level. Other packs follow later (Python: PEP 8 and ruff; Rust: clippy and the API Guidelines; Kotlin: the official coding conventions; TypeScript: the project's linter).
- The **templates stay the silent standard.** Check that they match the `Always` section. They already do: `part1`/`part2` are pure, the test file is separate, the day is one `package main`.
- Add `standards.md` to the pack file list in `core/AGENTS.md` line 26.

### 4.2 Customization (`.coach/config.toml`)
```toml
standards = "light"          # off | light | strict
standards_file = ""          # optional path, e.g. ".coach/standards.local.md"; appended after the pack's file and wins on conflict
```
- `off`: standards never come up unless the learner asks ("is this idiomatic?" still gets an answer).
- `light` (default): **Always** and **Light** sections. The puzzle-pragmatic level.
- `strict`: all three sections. For learners whose onboarding goal is "learn Go for work".
- **Choosing a style source**: no `google`/`uber` switch. Strict *is* the Google/Uber-flavoured level, distilled and linked. Maintaining parallel copies of each guide would cost more than it teaches. Learners who want a specific house style put it in `standards_file`, which can be their team's rules or a few lines like "we follow Uber". The coach reads that file the same way it reads the pack's.
- **Onboarding**: the custom pass gets one question: "Should reviews cover Go conventions? light (puzzle-pragmatic), strict (production habits), or off". The goal "learn the language for work" defaults to `strict`.
- **Commands**: `::set standards strict`. Add `"standards": "light"` to `TOGGLE_DEFAULTS` in `core/coach/bin/coachlib.py`, and update the README settings table.

### 4.3 When the coach applies standards
| Moment | Standards? |
|---|---|
| `coach-day` (scaffold, explain-back) | No talk. The templates show them by example. |
| `coach-hint`, all rungs, and bug-hunting | **Never.** An L4 skeleton follows `idioms.md` and the `Always` names, silently. |
| `language_tips` while solving | Only correctness footguns (`footguns.md`), never style. |
| Language-track questions ("how do I…") | The answer is idiomatic, and may add one clause of convention if asked. |
| `coach-review` after the solve | **Yes, the main place.** Quick depth: at most **one** standards bullet, and only if it outranks idioms and complexity. Thorough depth: a short "Conventions" section with the level label and why it matters. Never a rewrite. |
| `coach-review` on an unsolved part | Only if the learner asks about style. |
| `coach-test` | Test-style rules (`got`/`want`, table tests, `t.Helper`, failure messages) for the tests the coach writes or reviews. |
| `coach-solve` (last resort) | The solution follows standards at the configured level, because it's a model answer. |
| Concept log | Optional concepts: `Errors as values`, `Table tests`, `Package layout`. These are already partly in `concepts.md`. |

Suggested addition to `coach-review/SKILL.md` step 1:
> **Conventions.** If the `standards` toggle isn't `off`, read `.coach/pack/standards.md` up to that level (plus `standards_file` if set). A convention finding names its level ("Go-wide" or "production habit, optional here") and links the source. Quick depth: at most one, and only if it teaches more than the idiom and complexity bullets.

### 4.4 Bringing your own skills (spf13/go-skills alongside)
Supported, documented, never installed by default.
- **Install:** Claude Code: `/plugin marketplace add spf13/go-skills` then `/plugin install go@go-skills`. Pi, Codex and others: symlink `go/` into `.agents/skills/` in the AoC repo. Only `go` is useful. Skip the other six.
- **Conflict risks:** (a) its description fires on any `.go` file, including mid-puzzle; (b) its voice ("write the one line", "fix the root cause") pushes the agent to edit the learner's code; (c) "never cut error wrapping" contradicts the pack's `mustAtoi` guidance; (d) it recommends third-party modules (afero, go-cmp) and 1.26+ features.
- **Mitigations:**
  1. A **precedence clause in `core/AGENTS.md`**: "Coach rules come first. Other installed skills (e.g. `go@go-skills`) are reference material for **review and language questions only**. They never decide whether to write puzzle code, never apply during hints, and don't override the pack's puzzle-pragmatic rules (e.g. `must` helpers). The module's `go` directive is the version floor."
  2. `coach-review` may say "for production-grade depth, the `go` skill (spf13/go-skills) is installed and agrees or disagrees here", so the learner sees it as one source among several.
  3. Claude Code: a learner can turn it off per repo with `"enabledPlugins": {"go@go-skills": false}` in `.claude/settings.local.json`, and leave it on in their other Go projects.
  4. Old-school mode's guard already blocks edits to solution files, whatever skill is asking.
- `coach-setup` could detect an installed `go@go-skills` (in `/plugin` output, or `.agents/skills/go`) and mention the precedence rule once.

### 4.5 Draft: `packs/go/standards.md`

```markdown
# Go standards for AoC

Conventions to teach in **review and test help only**, never during hints. Read up to the `standards`
level (light = Always + Light, strict = all). Say why and which level; never rewrite. Floor: the `go` line in go.mod.

## Always (Go-wide; true in any Go code)
- **gofmt and go vet are clean.** Run the pack's `format` and `lint` commands, then discuss.
- **Names:** MixedCaps, never snake_case. Initialisms keep case (`ID`, `parseURL`). Short names
  for short scopes (`p`, `n`, `q`); longer for package level. Receivers: 1–2 letters, consistent.
- **Happy path left.** Return or `continue` early; no `else` after `return`. Deep nesting = extract a func.
- **Stdlib first.** `slices`, `maps`, `strings.Cut`, `strings.Fields`, built-in `min`/`max` before hand-rolled loops.
- **Don't drop errors silently.** `x, _ := strconv.Atoi(s)` hides bugs; use a named `must…` helper or handle it.
- **One day, one `package main`.** Split into files (`parse.go`, `grid.go`) before packages.
  Shared code goes in the named `aoc` package; never `utils`/`helpers`/`common`.
- **`part1`/`part2` are pure:** take the input string, return the answer. I/O stays in `main`.
- **Tests:** table tests with `t.Run`; messages read `part1(example) = 12, want 13` (got before want);
  `t.Helper()` in assertion helpers; stdlib `testing` only.

## Light (puzzle-pragmatic: fine here, and say why)
- **`mustAtoi` / panic on malformed input is fine:** input is trusted and fixed. Production code returns errors (Uber "Don't Panic").
- **Package-level tables are fine** (`var dirs = [4]P{…}`); package-level *mutable* state is not (it breaks tests and part 2).
- **Name meaningful types.** `type P struct{ X, Y int }` beats `[2]int` once it is a map key or has methods.
- **No interfaces until two types need one.** A `Solver` interface for 25 days is ceremony.
- **Comments say why, not what.** One line above a non-obvious trick (e.g. why mod-wrap) beats ten narrating lines.
- **Don't optimise blind.** Measure with the pack's `bench` command before micro-tuning.

## Strict (production habits, opt-in)
- **Parse returns errors:** `parse(input string) (T, error)`, wrapped with context:
  `fmt.Errorf("line %d: %w", i+1, err)`. Exit (`log.Fatal`/`os.Exit`) only in `main`.
- **Error strings:** lowercase, no trailing punctuation (`"bad move %q"`).
- **No stutter, no `Get`:** `grid.New`, not `grid.NewGrid`; `p.Neighbors()`, not `p.GetNeighbors()`.
- **Doc comments** on every exported identifier in `aoc/`, starting with its name.
- **Zero values do work:** `var seen map[P]bool` is nil until made; prefer `seen := map[P]bool{}`; `var xs []int` is a valid empty slice.
- **Struct literals use field names** once there are more than two fields.
- **Extra linting (optional):** `staticcheck ./...` if the learner installs it; never add it to go.mod.

## Not for AoC (say so if the learner reaches for them)
`internal/`, layered packages, functional options, dependency injection, context threading,
sentinel/typed errors, mocks, afero, go-cmp, worker pools.

Sources: go.dev/doc/effective_go · go.dev/wiki/CodeReviewComments · go.dev/wiki/TestComments ·
google.github.io/styleguide/go · github.com/uber-go/guide · go.dev/doc/modules/layout · github.com/spf13/go-skills
```
(About 50 lines. Every rule compiles on Go 1.24.)

---

## 5. Recommendation: **adapt**

- **Not adopt** (installing go-skills as the standards layer): it's built for production services and agent-written code. It fires on every `.go` file, contradicts our `mustAtoi` guidance, pulls in third-party dependencies and 1.26+ features, and is about 10x the size we need.
- **Not vendor**: MIT allows it, but 90% of it is irrelevant and it goes stale monthly.
- **Not skip**: the learner's request is sound. Conventions are part of learning a language, and review is a natural place to teach them. go-skills' main themes (clear over clever, flat, stdlib first, no premature interfaces) are exactly right for AoC.
- **Adapt:** a roughly 50-line `standards.md` per pack, with levels and source links. Add a `standards` toggle (default `light`), a `standards_file` for a house style, and hooks in `coach-review` and `coach-test` only. Put a precedence clause in `AGENTS.md`, and document go-skills as an optional companion.

### Implementation checklist (for later; nothing changed yet)
1. `packs/go/standards.md` (draft above). Add `standards.md` to the file tree in `packs/SPEC.md` and the pack file list in `core/AGENTS.md`.
2. `coachlib.py` `TOGGLE_DEFAULTS`: `"standards": "light"`, `"standards_file": ""`. Add both to the README settings table and the onboarding custom pass.
3. `core/skills/coach-review/SKILL.md`: the "Conventions" step from 4.3. `coach-test`: read the test rules from `standards.md`.
4. `core/AGENTS.md`: the precedence clause from 4.4.
5. `docs/HOWTO.md`: "Want stricter Go? `::set standards strict`, or install spf13/go-skills, and here's how they coexist."
6. Later: `standards.md` for the Python, Rust, Kotlin and TypeScript packs.
