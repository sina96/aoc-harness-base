# Language pack spec

A pack teaches AoC Coach a language: how to scaffold a repo and a day, how to run and test, and what to teach. The installer copies it to `.coach/pack/` in the learner's repo, and the skills read it from there.

To add a language, copy the closest existing pack, change it, then run the checklist at the bottom. An agent can do this from this spec.

## Files

```
packs/<name>/
├── pack.toml          # required: machine-readable config (below)
├── primer.md          # "thinking in <lang> for AoC", 6–10 bullets; onboarding condenses it to 5–8 lines
├── idioms.md          # short, copyable idioms: parsing, grids/points, collections, memoization, tests
├── footguns.md        # language traps that bite in AoC (overflow, sort order, mutability, …)
├── concepts.md        # language concepts AoC exercises (feeds the concept log)
├── viz.md             # printing a grid with highlights, ANSI frames, DOT output
├── standards.md       # language standards for reviews: ## Light / ## Strict / ## Skip for AoC / ## Tooling
└── templates/
    ├── repo/          # files for a fresh repo (scaffolded once; existing files are kept)
    └── day/           # files for one day (via `coach.py new-day YEAR DAY`; existing files are kept)
```

Keep the Markdown short: it's read by agents on demand, and every line costs context.

## `pack.toml`

```toml
name = "go"                 # folder name, used with --lang
display = "Go"
ext = "go"                  # source extension (used for scratch files)

[toolchain]
# `coach.py doctor` runs each cmd and compares the first version-looking line with `min`.
checks = [
  { cmd = ["go", "version"], min = "1.24", install = "https://go.dev/dl/" },
  # optional: recommend = "25" adds a "(25 recommended)" note when the installed version works but is older
]

[layout]
day_dir = "{year}/day{day2}"                                   # informational
day_detect = '^(?P<year>\d{4})/day(?P<day>\d{2})/main\.go$'      # regex over repo-relative paths; the progress page uses it
solution_globs = ["[0-9][0-9][0-9][0-9]/day*/**/*.go"]          # what old-school mode protects
test_globs = ["**/*_test.go"]                                   # always editable, and subtracted from solution_globs
inputs_dir = "inputs"
gitignore = []                                                  # extra lines for the managed .gitignore block (build dirs, …)

[commands]
setup = []                              # shell commands run once after a fresh scaffold (e.g. "gradle wrapper")
run = "go run ./{year}/day{day2}"
test = "go test ./{year}/day{day2}"
bench = "go test -bench=. ./{year}/day{day2}"
lint = "go vet ./..."
lint_strict = "staticcheck ./..."      # optional: used at standards = strict
format = "gofmt -w ."
```

Placeholders in `[commands]`: `{year}`, `{day}` (no padding), `{day2}` (two digits).

**Globs** (identical semantics in `guard.py` and Pi's `coach.ts`):
- `**/` matches zero or more directories;
- `**` matches anything;
- `*` matches anything except `/`;
- `?` matches one character;
- `[0-9]` matches a character class.

Paths are repo-relative with `/`.

## Templates

Placeholders in **file names and contents**:
- `{{YEAR}}`, `{{DAY}}` (no padding), `{{DAY2}}` (two digits);
- `{{MODULE}}` (module or package name, default `aoc`).

A trailing `.tmpl` is removed from file names.

Conventions every pack follows:
1. **Inputs come from `inputs/<year>/dayDD.txt`**; examples from `dayDD.example.txt` (part 2 may use `dayDD.example2.txt`, falling back to the first). Provide `read_input` / `read_example` helpers in `templates/repo/`. The input helper prints where to paste the input when it's missing.
2. **The day file** has `part1` and `part2` returning a placeholder (`0`) and a `main` that prints both. Puzzle logic, including commented hints, is the learner's to write.
3. **The day test** reads the example from disk, has `example1Want`/`example2Want` (or similar) set to `0`, and skips while those are `0` or the example is missing. Puzzle text stays out of the repo.
4. **Tests live in their own file** matching `test_globs`, so they stay editable in old-school mode (Rust uses `#[path]` to pull in `src/bin/tests/…`).
5. **64-bit integers** for answers, where the language makes you choose.
6. **Standard library first.** Add a third-party dependency only when the ecosystem needs one to run tests (e.g. pytest).
7. **Minimums, not pins.** Set the lowest version the templates need (`go 1.24`, edition 2024, `requires-python >=3.11`) and recommend the latest stable in `primer.md` and the toolchain `install` hint. Leave out files that pin an exact toolchain (`rust-toolchain.toml`, `.python-version`, `.java-version`, `.nvmrc`), because they break the build for anyone on another version.

## `standards.md`
The coach reads it in post-solve reviews and test help, at the learner's `standards` level (`off` / `light` / `strict`). Hints stay about the puzzle. It has four fixed headings:
- **Light**: what matters even in puzzle code (formatter and linter clean, naming, function shape, trusted-input error handling, test style). Say *why* puzzle code may differ from production.
- **Strict**: production habits, opt-in (typed parsing, full error handling, docs, pedantic lints).
- **Skip for AoC**: production advice the coach leaves out for puzzles. This section matters most, because it keeps generic advice from creeping in.
- **Tooling**: the `format` / `lint` / `lint_strict` commands.

Keep it to about 25–35 lines. A learner's `.coach/standards.md` with the same headings replaces the pack's.

## Checklist for a new pack
```sh
./install.sh --target /tmp/aoc-<name> --lang <name> --yes
cd /tmp/aoc-<name>
python3 .coach/bin/coach.py doctor           # toolchain lines say ok
python3 .coach/bin/coach.py new-day 2026 1   # creates the day + test
printf '1\n2\n' > inputs/2026/day01.example.txt; printf '3\n' > inputs/2026/day01.txt
<test command>                               # passes, with tests skipped
<run command>                                # prints "part 1: 0" and "part 2: 0"
<format> && <lint>                           # a fresh day is already clean
# then set example1Want to a non-zero value: the test must now fail
```
