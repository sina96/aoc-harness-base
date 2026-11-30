# Recap: patterns that come back every year

Advent of Code reuses a small set of ideas. This sheet is the coach's source for recaps and warm-ups. It's language-neutral: show the code side in the learner's language, using `.coach/pack/idioms.md`.

## How the coach uses it
- **On request.** "recap" gets a menu of the topics below, with the learner's growing areas from `profile.md` first. "recap grids" gets that topic: the idea in 3 to 6 lines, a generic snippet in their language, and the usual trap. Offer one small warm-up drill (not an AoC puzzle) they can write in `scratch/`.
- **Before the season or a new year.** Offer a short tour of the learner's growing areas, one topic at a time.
- **After a solve.** In the review, name the pattern the day used and link it to this sheet, so the concept log builds up.
- **While a part is unsolved,** a recap stays generic. Saying which pattern fits the current puzzle is rung L2 on the ladder, so it waits for a hint request.

## Topics

### Parsing
- **Signs:** blocks separated by blank lines, a grid followed by a list of moves, numbers buried in text.
- **Idea:** split into blocks first, then lines, then fields. Pull every integer out with a regex (`-?\d+`) when the format is noisy.
- **Trap:** a trailing newline giving an empty last line; negative numbers; Windows line endings.

### Grids and neighbours
- **Signs:** a map of characters, moves like `^>v<`, "adjacent" cells.
- **Idea:** store as rows of bytes, or as a map from point to cell for sparse or unbounded grids. Keep a list of 4 (or 8) direction offsets. Turning right is `(dx, dy) → (-dy, dx)` with y pointing down.
- **Trap:** mixing up `(x, y)` and `(row, col)`; reading out of bounds; a grid that wraps.

### Flood fill and connected regions
- **Signs:** "regions", "islands", "areas of the same plant", counting enclosed tiles.
- **Idea:** BFS or DFS from each unvisited cell, marking cells as you go. Perimeter counts edges to a different cell.
- **Trap:** recursion depth on big grids; counting a cell twice when it's queued twice.

### Shortest path, unweighted: BFS
- **Signs:** "fewest steps", every move costs the same.
- **Idea:** a queue plus a visited set; the first time you reach the goal is the shortest. Distances per cell come for free.
- **Trap:** marking visited when you pop instead of when you push, which blows up the queue.

### Shortest path, weighted: Dijkstra
- **Signs:** moves have different costs, "lowest total heat loss", turning costs extra.
- **Idea:** a priority queue ordered by cost. The state is often more than the position: position plus direction, or plus steps taken in a straight line.
- **Trap:** a state that's too small (position only) giving wrong answers; skipping stale queue entries.

### Exploring every option: DFS and backtracking
- **Signs:** "all paths", "longest path", "every way to place".
- **Idea:** recurse, try each choice, undo it on the way back. Prune when a branch can't beat the best so far.
- **Trap:** exponential time without pruning or memoization; forgetting to undo.

### Counting ways: memoization and dynamic programming
- **Signs:** "how many arrangements", "number of ways", part 2 multiplies the input by 5 or asks for a huge count.
- **Idea:** write the recursive count, then cache results by its arguments. A loop that fills a table is the same idea bottom-up.
- **Trap:** caching on mutable or too-detailed state so nothing ever hits; counts overflowing 32-bit ints.

### Simulation and cycle detection
- **Signs:** "after 1000000000 cycles", a state that evolves step by step.
- **Idea:** simulate, store each state with the step it first appeared. When a state repeats you know the cycle length, and you can skip ahead with modulo.
- **Trap:** an off-by-one in the skip; hashing a state that contains more than it should.

### Ranges and intervals
- **Signs:** seeds or IDs given as ranges with billions of values, "which numbers are covered".
- **Idea:** work with `(start, end)` pairs: sort, merge overlaps, split a range where another one cuts it. Never enumerate the values.
- **Trap:** inclusive vs exclusive ends; touching ranges that should merge.

### Number theory: LCM, modulo, CRT
- **Signs:** several loops or ghosts that must line up, "when do they all reach Z at once", huge step counts.
- **Idea:** find each cycle length, then the least common multiple. Offsets between cycles point to the Chinese remainder theorem.
- **Trap:** assuming cycles start at step 0 without checking the input; overflow.

### Geometry: area, distance, polygons
- **Signs:** a path of digging instructions, "how many tiles inside the loop", Manhattan distance.
- **Idea:** the shoelace formula gives a polygon's area from its corners; Pick's theorem converts area and boundary points into interior points. Manhattan distance is `|dx| + |dy|`.
- **Trap:** counting the boundary twice or not at all; filling a huge area cell by cell.

### Ordering and dependencies
- **Signs:** rules like "A must come before B", custom sort orders, card hands.
- **Idea:** a comparator from the rules, or a topological sort when the rules form a graph.
- **Trap:** a comparator that isn't consistent; assuming the rules are complete.

### Search on the answer
- **Signs:** "the first byte that blocks the path", "the smallest value that works", a yes/no check that flips once.
- **Idea:** binary search over the answer, running the check at each step.
- **Trap:** the check isn't monotonic; off-by-one at the boundary.

### Reading the input
- **Signs:** part 2 is impossible to brute force and the general case looks unsolvable, small assembly-like programs, suspiciously regular input.
- **Idea:** look at the real input: it often has structure the puzzle text doesn't promise (cycles that start at 0, a program that computes something simple). Print it, plot it, look for patterns.
- **Trap:** writing a general solution for a problem the input never asks.

### Bitmasks and small sets
- **Signs:** at most a few dozen switches, keys or valves; a state that's "which of these are on".
- **Idea:** store the set as bits in an integer: cheap to copy, compare and use as a cache key.
- **Trap:** operator precedence with `&` and `<<`; more items than bits.
