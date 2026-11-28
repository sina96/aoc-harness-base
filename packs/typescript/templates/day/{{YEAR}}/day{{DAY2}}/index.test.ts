import { expect, test } from "bun:test";
import { readExample } from "../../src/input.ts";
import { part1, part2 } from "./index.ts";

// Expected answers for the examples come from the puzzle text; 0 means "not filled in yet" (test skipped).
const example1Want = 0;
const example2Want = 0;

const ex1 = readExample({{YEAR}}, {{DAY}}, 1);
const ex2 = readExample({{YEAR}}, {{DAY}}, 2);

test.skipIf(ex1 === undefined || example1Want === 0)("part 1 example", () => {
  expect(part1(ex1 ?? "")).toBe(example1Want);
});

test.skipIf(ex2 === undefined || example2Want === 0)("part 2 example", () => {
  expect(part2(ex2 ?? "")).toBe(example2Want);
});
