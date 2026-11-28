# Python footguns in AoC

- **Mutable default arguments** (`def f(seen=set())`) are shared across calls.
- **`[[0] * w] * h`** repeats one row object `h` times. Use `[[0] * w for _ in range(h)]`.
- **`@cache` needs hashable arguments** and can grow memory without bound. Call `f.cache_clear()` between parts if inputs differ.
- **Deep recursion** hits the recursion limit (about 1000). Use an explicit stack, or raise `sys.setrecursionlimit` deliberately.
- **`list.pop(0)` is O(n).** Use `collections.deque`.
- **`//` floors toward −∞** (`-7 // 2 == -4`), and `%` follows the divisor's sign. That differs from Go, Rust and Kotlin.
- **Slow inner loops.** Prefer sets and dicts over list membership checks (`x in list` is O(n)).
