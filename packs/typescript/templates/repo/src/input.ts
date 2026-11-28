// Inputs live in inputs/<year>/dayDD.txt and are gitignored (AoC asks people not to share them).
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";

function root(): string {
  let dir = import.meta.dir;
  while (!existsSync(join(dir, "package.json"))) {
    const up = dirname(dir);
    if (up === dir) throw new Error("package.json not found");
    dir = up;
  }
  return dir;
}

const file = (year: number, day: number, suffix = "") =>
  join(root(), "inputs", String(year), `day${String(day).padStart(2, "0")}${suffix}.txt`);

export function tryInput(year: number, day: number): string | undefined {
  const f = file(year, day);
  return existsSync(f) ? readFileSync(f, "utf8").replace(/\n+$/, "") : undefined;
}

export function readInput(year: number, day: number): string {
  const s = tryInput(year, day);
  if (s === undefined) {
    console.error(`missing input: paste it into ${file(year, day)}`);
    process.exit(1);
  }
  return s;
}

/** Example n: 1 → dayDD.example.txt, 2 → dayDD.example2.txt (falls back to the first). */
export function readExample(year: number, day: number, n = 1): string | undefined {
  for (const s of n > 1 ? [`.example${n}`, ".example"] : [".example"]) {
    const f = file(year, day, s);
    if (existsSync(f)) return readFileSync(f, "utf8").replace(/\n+$/, "");
  }
  return undefined;
}
