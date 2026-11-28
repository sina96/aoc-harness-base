# Thinking in TypeScript for AoC

The coach condenses this to 5–8 lines for the learner's level.

- **Version**: the latest stable Bun and TypeScript are recommended; Bun 1.2+ works, and `typescript` tracks the latest release.
- **Bun runs `.ts` directly**, with no build step. `bun 2026/day07/index.ts`, `bun test 2026/day07`.
- **Arrays and their methods**: `split("\n")`, `map(Number)`, `filter`, `reduce`, `flatMap`, `toSorted`. Most parsing is one chain.
- **`number` is a float.** Integers are exact up to 2⁵³. Past that, use `bigint` (`123n`), which some AoC part 2s need.
- **Objects compare by reference.** `new Set([[1,2]])` never finds `[1,2]` again, so use string keys (`` `${x},${y}` ``) or numeric keys (`y * W + x`).
- **`Map` and `Set`** are the real hash maps. Plain objects are for fixed records.
- **Strict mode is on** (`noUncheckedIndexedAccess`): `grid[y]?.[x]` is `string | undefined`, which reminds you about the edges.
