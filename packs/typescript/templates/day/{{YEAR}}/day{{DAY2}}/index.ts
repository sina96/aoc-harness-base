// Day {{DAY}}, {{YEAR}}: https://adventofcode.com/{{YEAR}}/day/{{DAY}}
import { readInput } from "../../src/input.ts";

export function part1(input: string): number {
  void input;
  return 0;
}

export function part2(input: string): number {
  void input;
  return 0;
}

if (import.meta.main) {
  const input = readInput({{YEAR}}, {{DAY}});
  const time = process.argv.includes("--time");
  for (const [name, fn] of [
    ["part 1", part1],
    ["part 2", part2],
  ] as const) {
    const t0 = performance.now();
    const answer = fn(input);
    const ms = time ? `  (${(performance.now() - t0).toFixed(1)} ms)` : "";
    console.log(`${name}: ${answer}${ms}`);
  }
}
