# Go idioms for AoC

## Parsing
```go
for _, line := range strings.Split(input, "\n") { … }
a, b, _ := strings.Cut(line, " -> ")        // split once
var x, y int; fmt.Sscanf(line, "%d,%d", &x, &y) // fixed formats
fields := strings.Fields(line)               // any whitespace
re := regexp.MustCompile(`-?\d+`); nums := re.FindAllString(line, -1)
```

## Grids and points
```go
type P struct{ X, Y int }
func (p P) Add(q P) P { return P{p.X + q.X, p.Y + q.Y} }
var dirs = [4]P{{0, -1}, {1, 0}, {0, 1}, {-1, 0}}
grid := bytes.Split([]byte(input), []byte("\n")) // [][]byte, cheap
in := func(p P) bool { return p.Y >= 0 && p.Y < len(grid) && p.X >= 0 && p.X < len(grid[0]) }
```

## Collections
- Set: `seen := map[P]bool{}`; `if seen[p] { continue }`; `seen[p] = true`.
- Counter: `count := map[string]int{}`; `count[k]++` (the zero value does the work).
- Sorting: `slices.Sort(xs)`; `slices.SortFunc(ps, func(a, b P) int { return cmp.Compare(a.X, b.X) })`.
- Sorted map keys: `keys := slices.Sorted(maps.Keys(m))`.
- Queue (BFS): `q := []P{start}; for len(q) > 0 { p := q[0]; q = q[1:]; … }`. For big searches, use a head index.
- Priority queue (Dijkstra): implement `heap.Interface` once (`Len, Less, Swap, Push, Pop`) and reuse it.

## Memoization
```go
memo := map[key]int{}
var f func(k key) int
f = func(k key) int { if v, ok := memo[k]; ok { return v }; …; memo[k] = r; return r }
```

## Tests and benchmarks
Table tests: `for _, tc := range []struct{ in string; want int }{…} { t.Run(tc.in, …) }`. Benchmarks: `for b.Loop() { … }` (Go ≥ 1.24).
