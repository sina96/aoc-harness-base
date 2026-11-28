# TypeScript footguns in AoC

- **`sort()` without a comparator sorts as strings**: `[10, 9, 1].sort()` gives `[1, 10, 9]`.
- **Precision past 2⁵³.** Big products and sums need `bigint`. Mixing `bigint` and `number` throws.
- **Reference equality.** Arrays and objects as `Set`/`Map` keys never match a new copy. Use string or number keys.
- **`shift()` is O(n).** BFS on big grids crawls. Use an index queue.
- **`%` keeps the sign.** `((a % m) + m) % m` for wrap-around.
- **`parseInt` vs `Number`.** `parseInt("12abc")` is 12 while `Number("12abc")` is NaN. Pick one deliberately.
- **Trailing newline** in pasted examples gives an empty last line. The pack's readers trim it.
