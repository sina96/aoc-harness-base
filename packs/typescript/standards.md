# TypeScript standards for AoC code

For **post-solve review and test help only**. Hints are about the puzzle. Read up to the `standards` level: light = Light, strict = Light + Strict. Give the reason and the level for each point, and let the learner make the change.
Sources: typescriptlang.org/docs/handbook · biomejs.dev · Google TypeScript Style Guide

## Light
- **Formatter first:** the pack's `format` command (Biome) before a review; `lint` (`tsc --noEmit`) is clean.
- **Names:** `camelCase` for functions and variables, `PascalCase` for types and classes, `UPPER_SNAKE_CASE` only for true constants.
- **`const` by default**, `let` when reassigned, never `var`.
- **Shape:** `part1(input: string)` / `part2` are pure exports; I/O sits behind `import.meta.main`.
- **Types do work:** a `type Point = { x: number; y: number }` or a tuple type beats `any[]`. Let inference handle locals.
- **`noUncheckedIndexedAccess` is on on purpose:** handle `undefined` at grid edges instead of reaching for `!`.
- **Non-mutating array methods** (`toSorted`, `toReversed`) when the original is still used.
- **Tests:** `bun:test` with `expect(...).toBe(...)`, one per part from the example.

## Strict
- **Parse into types** (`function parse(input: string): Instr[]`) and use discriminated unions with an exhaustive `switch` for instruction sets.
- **`readonly`** on arrays and fields that shouldn't change.
- **Biome lint:** `bunx @biomejs/biome lint .`, with every rule it flags understood.
- **No `!` non-null assertions** except right after an explicit check.

## Skip for AoC
Classes for everything, dependency injection, barrel files, JSDoc on everything, branded types, error-class hierarchies, a separate build step.

## Tooling
- format: `bunx @biomejs/biome format --write .` · lint: `bunx tsc --noEmit` · strict: `bunx @biomejs/biome lint .`
