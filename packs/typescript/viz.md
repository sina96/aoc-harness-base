# Visualizing from TypeScript

Draw from the **example** input.

```ts
function show(grid: string[][], hl: Set<string>) {
  for (const [y, row] of grid.entries())
    console.log(row.map((c, x) => (hl.has(`${x},${y}`) ? `\x1b[33m${c}\x1b[0m` : c)).join(""));
}
```
- Step-by-step: `process.stdout.write("\x1b[H\x1b[2J")` then `await Bun.sleep(80)`.
- Graphs: print DOT edges and run `dot -Tsvg`.
