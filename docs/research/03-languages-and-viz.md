# 03 — Languages (Go, Kotlin, Rust) and Puzzle Visualization

Research date: 2026-11-28. Scope: AoC starters per language, input fetching etiquette, learner concept checklists and footguns, visualization options an agent can drive from a terminal, and a "language pack" spec for the base repo.

> Context: AoC 2025 cut the event to 12 days, ending mid-December ([AoC about page](https://adventofcode.com/2025/about), [Habr report](https://habr.com/en/news/971840/)). AoC 2026 is live and has no global leaderboard ([leaderboard](https://adventofcode.com/leaderboard)). I found no source confirming 2026's day count, so scaffolds should not hard-code 25 days. The AoC FAQ answers "No" to "Should I use AI to solve Advent of Code puzzles?" ([about](https://adventofcode.com/2025/about)), which fits the tutor-not-solver design.

---

## 1. Toolchains and starters

### Current toolchain versions (late 2026)

| | Latest stable | Recommended minimum for the base | Why |
|---|---|---|---|
| Go | 1.27.4 (1.27.0 released 2026-08-19) ([Go releases](https://go.dev/doc/devel/release)) | `go 1.24` in go.mod; install 1.26 or 1.27 | 1.21: `slices`, `maps`, `cmp`, builtin `min`/`max`. 1.22: `for i := range n` and per-iteration loop vars. 1.23: range-over-func iterators. 1.24: `testing.B.Loop` ([pkg.go.dev](https://pkg.go.dev/testing#B.Loop)). |
| Kotlin | 2.4.21 (2026-10-08), with 2.5.0 planned for Dec 2026 ([Kotlin releases](https://kotlinlang.org/docs/releases.html)) | KGP 2.4.21, Gradle 9.x (no newer than 9.7.0), JDK 21 through `jvmToolchain(21)` | KGP 2.4.20 and 2.4.21 support Gradle 7.6.3 to 9.7.0 ([KGP compat table](https://kotlinlang.org/docs/gradle-configure-project.html)). Gradle 9 needs JDK 17 or newer to run. |
| Rust | 1.100.1 (2026-11-27) ([Rust blog releases](https://blog.rust-lang.org/releases/)) | `edition = "2024"`, which needs rustc 1.85 or newer | Edition 2024 shipped with Rust 1.85.0 on 2025-02-20 ([blog](https://blog.rust-lang.org/releases/)). |

### Go

There is no official template. Community options:
- **jpillora/aoc-in-go** ([repo](https://github.com/jpillora/aoc-in-go)): one module with a `<year>/<day>/code.go` per day. Run `./run.sh 2023 1`. It re-runs on save and runs four combinations: example and user input, each for part 1 and part 2. You can narrow with `PART=2 INPUT=user`. It fetches the example automatically, and fetches the user input only when `AOC_SESSION` is set. It does not submit. Last pushed Dec 2024.
- **linusback/aoc-go-template** ([repo](https://github.com/linusback/aoc-go-template)): created with `gonew`. Downloads input and puzzle text, and can submit.
- **al-ce/go-aoc-template** ([listing](https://awesome.ecosyste.ms/projects/github.com%2Fal-ce%2Fgo-aoc-template)): a single binary run as `go run . <day> <part>`.
- **bfgray3/aoc-template** ([listing](https://awesome.ecosyste.ms/projects/github.com%2Fbfgray3%2Faoc-template)): multi-language, including Go. Pushed Nov 2025.

**Recommended layout for learners:** one module with one package per day. Each package gets its own `_test.go`, so `go test ./day05` works and each day stays isolated.
```
go.mod                      # module aoc; go 1.24
cmd/aoc/main.go             # `go run ./cmd/aoc -day 5 -part 1` → dispatch table
internal/aoc/input.go       # ReadInput(day) / Lines / Ints / Grid helpers
day05/day05.go              # func Part1(input string) int; func Part2(...)
day05/day05_test.go         # table test with the example
inputs/05.txt               # gitignored
```
- **Test:** use a table test with `[]struct{name, input string; want int}` and `t.Run`. Store the example as a raw string literal, or read it from `testdata/example.txt`. The `testdata/` directory is ignored by the go tool. Run `go test ./day05 -run Part1 -v`.
- **Benchmark (Go 1.24+):** `func BenchmarkPart1(b *testing.B) { in := load(); for b.Loop() { Part1(in) } }`. Setup placed before the loop is not timed ([B.Loop docs](https://pkg.go.dev/testing#B.Loop)). Run `go test ./day05 -bench . -benchmem`.

### Kotlin

- **Official JetBrains template:** `kotlin-hands-on/advent-of-code-kotlin-template` ([repo](https://github.com/kotlin-hands-on/advent-of-code-kotlin-template)). Create from it with "Use this template", not a fork, because a GitHub Action personalizes the new repo.
  - Layout: a flat `src/` with `DayNN.kt`, `Utils.kt` (`readInput(name)`, `String.md5()`), `DayNN.txt`, and `DayNN_test.txt`. `src/*.txt` is gitignored.
  - Build file: `kotlin("jvm") version "2.2.21"`, `sourceSets.main.kotlin.srcDir("src")`, Gradle wrapper 9.2.1 ([build.gradle.kts](https://raw.githubusercontent.com/kotlin-hands-on/advent-of-code-kotlin-template/main/build.gradle.kts)). The README asks for Java 11 or newer.
  - Note: the KGP table lists 2.2.21 as tested only up to Gradle 8.14 ([compat](https://kotlinlang.org/docs/gradle-configure-project.html)), so the template's Gradle 9.2.1 is outside that range. The base should bump to KGP 2.4.21.
  - Testing: there is no test framework. The template uses `check(part1(testInput) == 13)` inside `main()`. You run a day with the gutter Play button in IntelliJ.
  - An Amper-based variant also exists, according to the template README.
- **Recommended layout for the base:** keep the official flat style, which learners will recognize, and add real tests:
```
build.gradle.kts            # kotlin("jvm") 2.4.21; kotlin { jvmToolchain(21) }
                            # dependencies { testImplementation(kotlin("test")) }; tasks.test { useJUnitPlatform() }
settings.gradle.kts         # + foojay-resolver-convention so the JDK auto-provisions
src/main/kotlin/Day05.kt    # object Day05 { fun part1(input: List<String>): Long; fun part2(...) }
src/main/kotlin/Utils.kt
src/test/kotlin/Day05Test.kt  # kotlin.test @Test + assertEquals(…, Day05.part1(example))
inputs/Day05.txt            # gitignored
```
  - Run a day: `./gradlew run --args="5"` with the `application` plugin, or the Play button. Test: `./gradlew test --tests Day05Test`. The foojay plugin is recommended in the [KGP docs](https://kotlinlang.org/docs/gradle-configure-project.html).
  - Benchmark: for quick timing, use `measureTimedValue { part1(input) }` from kotlin.time. For serious measurement, use kotlinx-benchmark, which is JMH-based. JVM warm-up makes single-shot timings misleading, so teach that explicitly.

### Rust

- **fspoettel/advent-of-code-rust** ([repo](https://github.com/fspoettel/advent-of-code-rust)) is the best-maintained learner template.
  - Edition 2024, package v0.12.0 ([Cargo.toml](https://raw.githubusercontent.com/fspoettel/advent-of-code-rust/main/Cargo.toml)).
  - Layout: `src/bin/NN.rs` (one binary per day), `data/inputs/`, `data/examples/`, `data/puzzles/`. `.cargo/config.toml` sets `AOC_YEAR`.
  - Commands, all cargo aliases: `cargo scaffold 5 [--download]`, `cargo download 5`, `cargo read 5`, `cargo solve 5 [--release] [--submit 1]`, `cargo test --bin 05`, `cargo time 5 [--all --store]`, `cargo all`, `cargo today`.
  - Benchmarking: `cargo time` warms up, then runs each part for about 1 s.
  - Profiling: `--dhat` gives heap profiling.
  - Day template: `pub fn part_one(input: &str) -> Option<u64>`. Tests read `data/examples/NN.txt` through `template::read_file("examples", DAY)`, and `NN-2.txt` through `read_file_part` ([template.txt](https://raw.githubusercontent.com/fspoettel/advent-of-code-rust/main/src/template.txt)).
  - Download, read, and submit delegate to **aoc-cli 0.12.0**, installed with `cargo install aoc-cli --version 0.12.0`.
- **cargo-aoc** ([repo](https://github.com/gobanos/cargo-aoc)): a macro-based runner.
  - Parsers are marked `#[aoc_generator(dayN)]`, solvers `#[aoc(dayN, partM)]`, and the lib ends with `aoc_lib!{ year = … }`.
  - Commands: `cargo aoc input`, `cargo aoc -d 5 -p 1`, `cargo aoc bench` (Criterion).
  - Status: slower maintenance, with 36 open issues and 15 open PRs.
  - Fit for learners: weaker, because the macros hide `main` and the I/O.
- **Recommended:** fspoettel's layout, with one binary per day and a shared `lib.rs` for helpers. Run with `cargo solve N`, test with `cargo test --bin NN`. Remind learners to use `--release` when timing.

---

## 2. Input fetching, etiquette, git hygiene

- **Mechanism:** send `GET https://adventofcode.com/{year}/day/{d}/input` with the header `Cookie: session=<hex>`. The session value comes from the browser devtools cookie and expires in about a month ([fspoettel README](https://github.com/fspoettel/advent-of-code-rust)).
- **Where tools look for the session:**
  - aoc-cli checks `--session-file`, then the env var `ADVENT_OF_CODE_SESSION`, then `~/.adventofcode.session`, then `<config dir>/adventofcode.session` ([aoc-cli](https://github.com/scarvalhojr/aoc-cli)).
  - jpillora uses `AOC_SESSION` ([repo](https://github.com/jpillora/aoc-in-go)).
  - cargo-aoc uses `cargo aoc credentials <token>` ([repo](https://github.com/gobanos/cargo-aoc)).
  - Recommendation for the base: standardize on `~/.adventofcode.session` plus the env var `ADVENT_OF_CODE_SESSION`, so aoc-cli works unchanged.
- **Automation rules:** these come from the r/adventofcode automation wiki, which the AoC creator has contributed to. Reddit itself was unreachable, so these points come from search-result excerpts of a [mirror](https://reddit.birdcat.cafe/r/adventofcode/wiki/faqs/automation). Re-verify against the live wiki before quoting.
  - **Throttle:** no more than one request every few minutes. Private-leaderboard JSON: no more than one request per 15 min (900 s).
  - **Cache inputs:** download once and never re-fetch unless the file is missing or corrupt. Never fetch in a loop or on every run.
  - **User-Agent:** must identify the tool and the maintainer's contact info, for example `User-Agent: github.com/<you>/aoc-base by <email>`. Generic UAs such as `python-requests` or `Go-http-client` get blocked.
  - **README disclosure:** state in the README that the tool follows the guidelines.
  - Puzzle inputs are user-specific. Don't fetch before unlock (midnight EST/UTC-5), because early requests return 404 or 400.
- **Don't publish inputs or puzzle text:** "please don't include parts of Advent of Code like the puzzle text or your inputs" ([about](https://adventofcode.com/2025/about)). Recommended `.gitignore` for every pack:
  ```gitignore
  inputs/            # or data/inputs/, src/*.txt (Kotlin template)
  data/puzzles/
  *.session
  .adventofcode.session
  .env
  ```
  - Example inputs from the puzzle text are technically puzzle content too. To be safe, gitignore `examples/` as well, or keep examples only as inline test literals in private repos. Optionally use git-crypt if the learner wants to sync inputs.
- **Agent rule:** the agent may fetch each input once through the shared fetcher, which caches and sets the UA. It should never scrape puzzle text into the repo, and never auto-submit without the learner's explicit action.

---

## 3. Concept checklists and footguns

### Go
**Concepts:**
- `bufio.Scanner`, or `strings.Split(strings.TrimSpace(s), "\n")`. Long lines need `scanner.Buffer(...)`, because the default token limit is 64 KiB.
- Parsing: `strings.Fields`, `strings.Cut`, `strconv.Atoi`, `fmt.Sscanf` for fixed formats, `regexp` for messy lines.
- Slices vs arrays. Use `append`, and understand aliasing.
- Grids: `[][]byte` from `[]byte(line)`.
- Maps: `map[Point]int` with a comparable struct key such as `type Point struct{X, Y int}`, which avoids string keys. For sets, use `map[T]struct{}` or `map[T]bool`.
- Generics-era std helpers: `slices.Sort`, `slices.SortFunc` with `cmp.Compare`, `slices.Contains`, `slices.Index`, `maps.Keys` (an iterator), builtin `min`/`max`.
- `container/heap`: you implement the 5-method `heap.Interface` for Dijkstra. There is no generic PriorityQueue. Teach writing one once and keeping it in `internal/`.
- `container/list`, or a slice as a queue for BFS.
- Recursion with memo maps. `math` for float helpers only.

**Footguns:**
- Map iteration order is randomized, so sort the keys whenever output order matters.
- Modifying a slice while iterating, and `append` aliasing a shared backing array.
- Loop-variable capture bugs are fixed since Go 1.22.
- `int` is 64-bit on 64-bit platforms. Overflow wraps silently, with no panic.
- `%` is negative for negative operands, so use `((a % m) + m) % m`.
- Integer division truncates toward zero.
- `strings.Split` on a trailing newline yields an empty last element, so `TrimSpace` first.
- Copying a struct that contains slices is a shallow copy.
- Unused vars and imports are compile errors. This is great for learners but annoying when scaffolding.

### Kotlin
**Concepts:**
- `readLines()` / `lines()`, `split`, `toInt`/`toLong`, `Regex.findAll` / `destructured`.
- Collections API: `map`, `filter`, `sumOf`, `groupBy`, `groupingBy{}.eachCount()`, `associate`, `fold`, `zip`.
- `windowed(n)`, `chunked(n)`, `zipWithNext`.
- `sortedBy`, `maxBy`, `partition`, `flatMap`, `count`.
- Data classes as map keys, e.g. `data class P(val x: Int, val y: Int)` with an `operator fun plus`.
- Destructuring: `val (a, b) = line.split(" ")`.
- `Pair` / `Triple` and `to`.
- `Sequence` / `generateSequence` for lazy or infinite simulations.
- `when` expressions. Sealed classes / enums for directions.
- `MutableMap.getOrPut`, `getOrDefault`, `withDefault`.
- `ArrayDeque` for BFS. `java.util.PriorityQueue(compareBy { it.cost })` for Dijkstra.
- Extension functions for grids, e.g. `List<String>.at(p)`.
- `repeat(n)`. Tail recursion with `tailrec`. `buildList` / `buildSet`.
- `lcm`/`gcd`, which you write yourself. `BigInteger` is rarely needed.

**Footguns:**
- `Int` overflow is silent. AoC answers often exceed 2^31, so default to `Long` and use `sumOf { it.toLong() }`.
- `split(" ")` on multiple spaces yields empty strings, so use `split(Regex("\\s+"))` or `trim()` first.
- `List` is a read-only view, not immutable. Sharing a `MutableList` across states leaks mutations, so copy for every BFS state.
- `==` vs `===`. Arrays have no structural equals and make bad map keys, so use `List` or a data class.
- `IntArray` and `Array<Int>` differ in boxing and performance.
- JVM warm-up makes timings noisy.
- Deep recursion can throw `StackOverflowError`, so use an explicit stack or run on a thread with a bigger stack.
- Running a TUI (Mosaic) inside Gradle or IntelliJ breaks rendering.

### Rust
**Concepts:**
- Parsing: `input.lines()`, `split_whitespace`, `split_once`, `parse::<i64>()?` / `unwrap()`, `str::bytes()`, `char::to_digit`.
- Iterators: `map`, `filter_map`, `fold`, `sum`, `zip`, `windows`, `chunks`, `enumerate`, `rev`, `collect::<Vec<_>>()` and `collect` into `HashMap`/`HashSet`.
- Grids: `Vec<Vec<u8>>`, or a flat `Vec<u8>` with width. Neighbors via `checked_sub` or `isize` casts.
- Ownership and borrowing around grids. You can't hold `&mut grid[a]` and `&grid[b]` together, so compute first and then mutate, use indices, or use `split_at_mut`. `clone()` for each state copy.
- `HashMap::entry(k).or_insert(0) += 1`, `or_default()`, `and_modify`. `HashSet` with tuple keys.
- `VecDeque` for BFS.
- `BinaryHeap` is a max-heap, so use `Reverse((cost, node))` for Dijkstra.
- Pattern matching: `match`, `if let`, `let else`.
- Derives: `#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug, PartialOrd, Ord)]`.
- Memoization with `HashMap` passed as `&mut`.
- Common crates: `itertools` (`tuple_combinations`, `sorted`, `counts`, `cartesian_product`), `regex`, `rustc-hash`/`ahash` for faster hashing.

**Footguns:**
- Integer overflow panics in debug and wraps silently in release. Use `u64`/`i64` by default. `checked_*` / `wrapping_*` make intent explicit.
- `usize` subtraction underflows at grid edges and panics in debug.
- `as` casts truncate silently.
- `lines()` drops `\r` only on CRLF. An empty last line can still bite `split('\n')`.
- `%` is a remainder, not a modulo, so use `rem_euclid`.
- The default `HashMap` uses SipHash, which is slow but fine for learning.
- Recursion has no TCO and the stack overflows on deep DFS.
- Fighting the borrow checker usually means you should restructure into indices or functional updates. Don't sprinkle `Rc<RefCell>` around.
- Always time with `--release`.

---

## 4. Visualization options

| Option | How an agent produces it | Best for | Notes |
|---|---|---|---|
| ASCII/ANSI grid print | `print!` / `fmt` with `\x1b[H\x1b[2J` (home+clear) and color `\x1b[31m` | **Grids**, path overlays, **step-by-step simulation** (frame per step + sleep) | Zero dependencies, works in every language. Fastest feedback loop. Show `@`, `#`, `.` plus highlighted visited cells. |
| Mermaid | Write fenced ```mermaid in markdown. GitHub renders it. `mmdc` (mermaid-cli) exports to SVG | **Graphs** (small), **state machines** (`stateDiagram-v2`), **recursion trees** (`graph TD`), flowcharts of the algorithm | Good for explaining structure. Poor above ~50 nodes. Not for grids. |
| Graphviz DOT | Write `.dot`, then `dot -Tsvg g.dot -o g.svg` (`neato`/`sfdp` for big graphs) | **Graphs** of any size (puzzle networks, dependency DAGs, circuits), **recursion/memo trees** | Better auto-layout than Mermaid. Can dump directly from solution code. |
| Excalidraw JSON | Agent writes `.excalidraw` (an `excalidraw-diagram` skill is available here) | Hand-drawn **concept explanations**: interval overlap, "why this is BFS", whiteboard-style breakdowns | Best teaching feel. Laborious for data-driven pictures. |
| Self-contained HTML (SVG/canvas + inline JS) | Solution emits JSON frames → agent writes `viz.html` that embeds them, then `open viz.html` | **Simulation** with play/pause/scrub, large grids (canvas), **intervals/ranges** (SVG bars on a number line), heatmaps of distances | Most powerful. One file, no build step. Publishable as an artifact. |
| Terminal TUI libs | Rust **ratatui** 0.30 ([repo](https://github.com/ratatui/ratatui)). Go **Bubble Tea v2**, `charm.land/bubbletea/v2` with Elm-style Model/Update/View, plus Lip Gloss for styling ([repo](https://github.com/charmbracelet/bubbletea)). Kotlin **Mosaic** 0.18.0, Compose-based and experimental, needs the Compose compiler plugin, must run in a real terminal and not under Gradle/IDE ([repo](https://github.com/JakeWharton/mosaic)) | Interactive **step-through simulation** (keys: n = next step, p = prev) | A learning project on its own. Optional "stretch" for the learner. For Kotlin, plain ANSI is the pragmatic default. |
| Table/trace logs | Print a per-step table (step, state, queue size) | **Recursion** (indented call trace), DP tables, debugging | Underrated. Indent by depth for recursion trees. |

**Recommendations by puzzle shape:**
- **Grids:** start with an ANSI print, using a shared `render(grid, highlights)` helper in each pack. Move to an HTML canvas for large grids or heatmaps.
- **Graphs:** Graphviz DOT, generated from code. Use Mermaid for small hand-drawn explanations in markdown notes.
- **Intervals/ranges:** an SVG number line in HTML, or Excalidraw for the concept. An ASCII bar line works for small ranges: `[----)  [--)`.
- **Recursion trees:** Mermaid `graph TD` for the first 2 or 3 levels of a toy example, plus an indented trace log. Mark memo hits.
- **Step-by-step simulation:** an ANSI frame loop with `--viz` and `--delay`. Then an HTML scrubber fed by JSON frames. Then a TUI for keen learners.
- **Teaching principle:** visualize the example input, not the real input. It's small and matches the puzzle text, and the learner can verify by hand.

---

## 5. Language-pack spec (recommended)

Each language lives in `packs/<lang>/`. The agent reads `pack.toml` (or `pack.yaml`) as the machine contract and the markdown files as tutoring knowledge.

```
packs/<lang>/
  pack.toml            # machine-readable contract (below)
  README.md            # human overview: toolchain install, editor setup
  scaffold/            # files copied verbatim on repo init ({{year}}, {{module}} placeholders)
    .gitignore
    build files (go.mod / build.gradle.kts+settings / Cargo.toml+.cargo/config.toml)
    shared helpers (input reading, grid, point, priority queue, ANSI render)
  day-template/        # files stamped per day ({{day}}, {{day2}} = zero-padded)
    e.g. dayNN/dayNN.go + dayNN_test.go | DayNN.kt + DayNNTest.kt | src/bin/NN.rs
  concepts.md          # checklist: concept → when it shows up in AoC → tiny snippet; checkbox state lives in learner's progress file
  idioms.md            # cheat sheet: parse lines/ints/grid, neighbors, BFS, Dijkstra, memo, sets, sorting, gcd/lcm
  footguns.md          # pitfalls with symptom → cause → fix (overflow, map order, borrow errors…)
  viz.md               # how to render a grid/frames in this language + optional TUI lib recipe
  hints.md             # tutoring ladder: language-specific nudges ("try entry API", "use Long") — never solutions
```

`pack.toml` fields:
```toml
name = "rust"
min_toolchain = { rustc = "1.85", edition = "2024" }   # go = "1.24"; kotlin = "2.4.21", gradle = "9.x<=9.7", jdk = "21"
check_toolchain = ["rustc --version", "cargo --version"]
install_hint = "https://rustup.rs"
input_path = "data/inputs/{{day2}}.txt"
example_path = "data/examples/{{day2}}.txt"
[commands]
init     = "cargo build"
new_day  = "cargo scaffold {{day}}"          # or 'builtin' → agent stamps day-template/
run      = "cargo solve {{day}}"
run_part = "cargo solve {{day}} -- --part {{part}}"   # optional
test     = "cargo test --bin {{day2}}"
bench    = "cargo time {{day}}"
lint     = "cargo clippy"
fmt      = "cargo fmt"
[viz]
ansi_helper = "src/viz.rs"
tui_lib = "ratatui"
```
Go equivalents: `run = "go run ./cmd/aoc -day {{day}}"`, `test = "go test ./day{{day2}} -v"`, `bench = "go test ./day{{day2}} -bench . -benchmem"`.
Kotlin equivalents: `run = "./gradlew -q run --args={{day}}"`, `test = "./gradlew test --tests Day{{day2}}Test"`.

**Language-agnostic pieces that live outside packs, in a shared `core/`:**
- One input fetcher. It reads the session from `ADVENT_OF_CODE_SESSION` or `~/.adventofcode.session`, sets a contact User-Agent, caches inputs permanently, throttles, and refuses before unlock. It can be aoc-cli itself, which keeps the packs thin.
- A `.gitignore` baseline.
- The tutoring policy: hints ladder, no full solutions, and visualizing the example first.
- A per-learner progress file that tracks concepts met and days done.
- HTML viz templates (grid canvas, interval SVG, frame scrubber) that consume a common JSON frame format: `{"w":..,"h":..,"frames":[{"cells":[...],"highlights":[[x,y]],"note":"..."}]}`. Every language can emit this format, so viz tooling is written once.

**Design rules:**
1. Every pack exposes the same verbs: `init`, `new_day`, `run`, `test`, `bench`, `lint`. The agent never needs language-specific knowledge to drive the workflow.
2. The example test is mandatory in every day template, and it is the first thing the agent asks the learner to make pass.
3. Packs pin minimum versions and verify them with `check_toolchain` before scaffolding.
4. Footguns and hints are written as Socratic prompts, so the tutor surfaces them when a symptom appears (e.g. a wrong answer that is negative or around 2^31 → "what's the max value of your integer type?").
