# Go standards for AoC code

For **post-solve review and test help only**. Hints are about the puzzle. Read up to the `standards` level: light = Light, strict = Light + Strict. Give the reason and the level for each point, and let the learner make the change.
Sources: go.dev/doc/effective_go · go.dev/wiki/CodeReviewComments · go.dev/wiki/TestComments · google.github.io/styleguide/go · github.com/uber-go/guide · github.com/spf13/go-skills

## Light
- **gofmt and go vet are clean.** Run the pack's `format` and `lint` commands first, then discuss what they found.
- **Names:** MixedCaps, never snake_case. Initialisms keep their case (`ID`, `parseURL`). Short names for short scopes (`p`, `n`, `q`). Receivers are 1–2 letters, used consistently.
- **Happy path on the left.** Return or `continue` early. No `else` after `return`. Deep nesting means extract a function.
- **Standard library first.** `slices`, `maps`, `strings.Cut`, `strings.Fields` and built-in `min`/`max` before hand-rolled loops.
- **No silently dropped errors.** `x, _ := strconv.Atoi(s)` hides bugs. Use a named `mustAtoi` helper or handle the error.
- **`mustAtoi` / panicking on malformed input is fine here:** puzzle input is fixed and trusted. Production code returns errors.
- **One day, one `package main`.** Split into files (`parse.go`, `grid.go`) before reaching for packages. Shared code goes in the `aoc` package; never `utils`/`helpers`/`common`.
- **`part1`/`part2` are pure:** they take the input string and return the answer. I/O stays in `main`.
- **Package-level tables are fine** (`var dirs = [4]P{…}`). Package-level *mutable* state is not: it breaks tests and part 2.
- **Name meaningful types.** `type P struct{ X, Y int }` beats `[2]int` once it's a map key or has methods.
- **Comments say why, not what.** One line above a non-obvious trick.
- **Tests:** table tests with `t.Run`. Messages read `part1(example) = 12, want 13` (got before want). Use `t.Helper()` in assertion helpers and only the standard `testing` package.

## Strict
- **Parsing returns errors:** `parse(input string) (T, error)` wrapped with context (`fmt.Errorf("line %d: %w", i+1, err)`). Exit only in `main`.
- **Error strings** are lowercase with no trailing punctuation.
- **No stutter, no `Get`:** `grid.New`, not `grid.NewGrid`; `p.Neighbors()`, not `p.GetNeighbors()`.
- **Doc comments** on every exported identifier in `aoc/`, starting with its name.
- **Zero values do work:** `var xs []int` is a valid empty slice. A nil map needs `make` before writes.
- **Struct literals use field names** once there are more than two fields.
- **Measure before optimizing**, with the pack's `bench` command.
- Extra linting: `staticcheck ./...` if the learner installs it (never added to go.mod).

## Skip for AoC
`internal/`, layered packages, interfaces before two types need one (a `Solver` interface for every day is ceremony), functional options, dependency injection, `context` threading, sentinel/typed errors, mocks, third-party test libraries, worker pools.

## Tooling
- format: `go fmt ./...` · lint: `go vet ./...` · strict extra: `staticcheck ./...` (optional install)
