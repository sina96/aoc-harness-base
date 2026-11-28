# Python idioms for AoC

## Parsing
```python
lines = data.splitlines()
blocks = [b.splitlines() for b in data.split("\n\n")]
nums = list(map(int, re.findall(r"-?\d+", line)))
a, _, b = line.partition(" -> ")
grid = {(x, y): c for y, row in enumerate(lines) for x, c in enumerate(row)}  # dict grid: no bounds checks
```

## Collections
- `Counter(xs).most_common(3)`; `defaultdict(list)`; `deque([start])` with `popleft()`.
- `heapq.heappush(pq, (cost, node))`, a min-heap of tuples.
- `itertools.pairwise`, `combinations`, `product`, `accumulate`, `batched` (3.12+).
- `sorted(xs, key=lambda p: (p.y, p.x))`.

## Points
`DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]`; with a dict grid, `grid.get((x + dx, y + dy))` is `None` off the edge.

## Memoization
```python
from functools import cache


@cache
def ways(i: int, rest: tuple[int, ...]) -> int: ...
```
Arguments must be hashable: use tuples, not lists.

## Tests
pytest functions with plain `assert`. `pytest.skip(...)` for unfinished examples.
