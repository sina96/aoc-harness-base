// Shell-command decisions of the Pi guard (coach.ts), from the cases shared with tests/test_guard.py.
// Run: bun test tests/
import { expect, test } from "bun:test";
import { mkdtempSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { decide } from "../core/adapters/pi/.pi/extensions/coach.ts";

type Case = { cmd: string; want: "allow" | "deny"; mode?: string; why?: string };
const cases: Case[] = JSON.parse(readFileSync(join(import.meta.dir, "guard_cases.json"), "utf8")).shell;

const root = realpathSync(mkdtempSync(join(tmpdir(), "aoc-guard-")));
mkdirSync(join(root, ".coach"));
writeFileSync(join(root, ".coach", "config.toml"), "");
writeFileSync(
  join(root, ".coach", "policy.json"),
  JSON.stringify({
    protect_always: [".coach/state.json", ".coach/policy.json", ".coach/bin/**", ".coach/manifest.json"],
    solution_globs: ["[0-9][0-9][0-9][0-9]/day*/**/*.go"],
    test_globs: ["**/*_test.go"],
    user_only: ["coach\\.py[\\\"']?\\s+(mode|set)\\b"],
  }),
);

for (const c of cases) {
  const mode = c.mode ?? "coach";
  test(`${c.want} [${mode}] ${c.cmd.split("\n")[0]}`, () => {
    writeFileSync(join(root, ".coach", "state.json"), JSON.stringify({ mode }));
    expect(decide(root, root, "shell", [], c.cmd) ? "deny" : "allow").toBe(c.want);
  });
}
