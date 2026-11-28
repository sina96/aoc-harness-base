# Thinking in Python for AoC

The coach condenses this to 5–8 lines for the learner's level.

- **Strings and comprehensions do most parsing.** `[int(x) for x in line.split()]`, `data.split("\n\n")`, `re.findall(r"-?\d+", line)`.
- **Ints never overflow.** Big part 2 answers are free. Speed is the limit, not size.
- **Tuples are your points and states.** They're hashable, so `(x, y)` works in `set`/`dict`. `complex` numbers make neat 2-D points too.
- **`collections` and `itertools` are the toolkit**: `Counter`, `defaultdict`, `deque` (BFS), `heapq` (Dijkstra), `itertools.combinations/product/pairwise`.
- **`functools.cache`** memoizes a recursive function in one line.
- **Version**: the latest stable Python is recommended (`uv python install`); anything from 3.11 works.
- **Run and test**: `uv run python -m y2026.day07.solution`, `uv run pytest y2026/day07`.
