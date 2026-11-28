# Visualizing from Go

Draw from the **example** input.

```go
// Print a grid with highlighted points (ANSI color), e.g. a BFS frontier or a path.
func show(grid [][]byte, hl map[P]bool) {
	for y, row := range grid {
		for x, c := range row {
			if hl[P{x, y}] { fmt.Printf("\x1b[33m%c\x1b[0m", c) } else { fmt.Printf("%c", c) }
		}
		fmt.Println()
	}
}
```
- Step-by-step: `fmt.Print("\x1b[H\x1b[2J")` (home + clear) before each frame, then `time.Sleep(80 * time.Millisecond)`.
- Graphs: print Graphviz DOT (`fmt.Printf("%q -> %q\n", a, b)`) and run `dot -Tsvg`.
- Optional TUI stretch: Bubble Tea (`charm.land/bubbletea/v2`).
