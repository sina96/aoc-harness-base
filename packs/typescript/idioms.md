# TypeScript idioms for AoC

## Parsing
```ts
const lines = input.split("\n");
const blocks = input.split("\n\n").map((b) => b.split("\n"));
const nums = (line.match(/-?\d+/g) ?? []).map(Number);
const [a, b] = line.split(" -> ");
const grid = input.split("\n").map((l) => [...l]);
```

## Keys, sets and maps
```ts
const key = (x: number, y: number) => `${x},${y}`;   // or y * W + x for speed
const seen = new Set<string>();
const count = new Map<string, number>();
count.set(k, (count.get(k) ?? 0) + 1);
```

## Collections
- `Object.groupBy(xs, (x) => x.kind)`, `Map.groupBy` for grouping.
- `toSorted((a, b) => a - b)` (non-mutating). Plain `sort()` sorts **strings** by default.
- BFS: `const q = [start]; for (let i = 0; i < q.length; i++) { const p = q[i]!; … q.push(n); }` (an index queue: `shift()` is O(n)).
- Priority queue: there isn't one built in. Write a small binary heap once and keep it in `src/`.

## Memoization
`const memo = new Map<string, number>(); function f(k: string): number { const hit = memo.get(k); if (hit !== undefined) return hit; … }`

## Tests
`bun:test` with `expect(...).toBe(...)`; `test.skipIf(cond)` for unfinished examples.
