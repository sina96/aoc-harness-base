# Thinking in Go for AoC

The coach condenses this to 5–8 lines for the learner's level.

- **Read everything, then split.** `strings.Split(input, "\n")` for lines, `strings.Split(input, "\n\n")` for blocks, `strings.Fields` for whitespace-separated tokens.
- **Parse explicitly.** `strconv.Atoi` returns `(int, error)`. For puzzles, a tiny `mustAtoi` helper that panics is fine and honest.
- **Grids are `[][]byte`.** `[]byte(line)` per row; index as `grid[y][x]`. Points are `struct{ X, Y int }`, comparable, so they work as map keys.
- **Sets are maps.** `map[Point]bool` or `map[Point]struct{}`. Queues are slices with a head index.
- **The standard library is enough.** `slices`, `maps`, `strings`, `strconv`, `container/heap` and the built-in `min`/`max` cover nearly every day. No frameworks.
- **Plain loops are idiomatic.** Go favours a clear `for` loop over clever chains.
- **`int` is 64-bit.** Big AoC answers fit, but overflow wraps silently.
- **Version**: the latest stable Go is recommended; anything from 1.24 works (`go.mod` sets the minimum).
- **Run and test**: `go run ./2026/day07`, `go test ./2026/day07`.
