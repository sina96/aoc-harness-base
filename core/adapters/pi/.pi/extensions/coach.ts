/**
 * AoC Coach for Pi (managed by aoc-harness-base).
 *
 * - Guard: blocks edit/write (and obvious bash writes) to protected paths, using the same rules and
 *   glob semantics as .coach/bin/guard.py. Keep the two in sync. A tutoring guardrail, not a security boundary.
 * - Context: injects the coach line + learner profile into the system prompt before each run.
 * - Status: "AoC 2026·D07·P1 · L2 · coach" in the footer.
 * - Commands: /coach (mode|set|day|part|status|report|doctor …) and /hint [rung or question].
 */
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { existsSync, readFileSync } from "node:fs";
import { isAbsolute, join, normalize, relative, sep } from "node:path";
import { homedir } from "node:os";
import { fileURLToPath } from "node:url";

type State = {
  mode: "coach" | "old-school";
  current?: { year?: number | null; day?: number | null; part?: number };
  days?: Record<string, { hints?: Record<string, number>; solved?: Record<string, string> }>;
};
type Policy = { protect_always?: string[]; solution_globs?: string[]; test_globs?: string[]; user_only?: string[] };

const MSG_STATE = "AoC Coach: .coach state and scripts belong to the learner. They change modes and settings with /coach mode and /coach set.";
const MSG_OLD_SCHOOL = "AoC Coach (old-school mode): puzzle source files are the learner's to write. Offer guidance at the current rung, put an L4 skeleton in a scratch file, or help with tests.";
const MSG_USER_ONLY = "AoC Coach: mode and settings changes are user-only (/coach mode, /coach set).";
const MSG_CORRUPT = "AoC Coach: .coach/state.json is unreadable, so solution edits are paused. Ask the learner to fix it or run /coach mode coach.";
const WRITE_MARKERS = /(?:^|[\s;&|(])(?:>>?|tee|sed\s+-i|perl\s+-[a-z]*i|cp|mv|rm|touch|truncate|dd|install|ln|rsync)(?=\s|$)|[^\s<>&0-9]>>?|\b(?:open\([^)]*['"][wa]|writeFile|write_text|WriteFile|fs\.write)/;

/** Same semantics as coachlib.glob_to_regex: `**\/` = 0+ dirs, `**` = anything, `*` = no slash, `?`, [..]. */
const globCache = new Map<string, RegExp>();
function globToRegex(glob: string): RegExp {
  const hit = globCache.get(glob);
  if (hit) return hit;
  let out = "";
  for (let i = 0; i < glob.length; i++) {
    const c = glob[i];
    if (glob.startsWith("**/", i)) { out += "(?:.*/)?"; i += 2; continue; }
    if (glob.startsWith("**", i)) { out += ".*"; i += 1; continue; }
    if (c === "*") out += "[^/]*";
    else if (c === "?") out += "[^/]";
    else if (c === "[") {
      const j = glob.indexOf("]", i);
      if (j === -1) out += "\\[";
      else { out += "[" + glob.slice(i + 1, j).replace(/\\/g, "\\\\") + "]"; i = j; }
    } else out += c.replace(/[.+^${}()|\\]/g, "\\$&");
  }
  const re = new RegExp("^" + out + "$");
  globCache.set(glob, re);
  return re;
}
const matchesAny = (p: string, globs: string[] = []) => globs.some((g) => globToRegex(g).test(p));

function readJson<T>(path: string): T | undefined {
  try { return JSON.parse(readFileSync(path, "utf8")) as T; } catch { return undefined; }
}

// Installed as a Pi package (pi install -l), this file sits at <package>/core/adapters/pi/.pi/extensions/coach.ts
// and the engine scripts ship with the package. Copied into a repo (vendor mode), the scripts are in <repo>/.coach/bin.
const PACKAGE_ROOT = fileURLToPath(new URL("../../../../../", import.meta.url));
const PACKAGED = existsSync(join(PACKAGE_ROOT, "core", "coach", "bin", "coach.py"));
const PYTHON = process.env.AOC_COACH_PYTHON || "python3";

function script(root: string, name: string): string {
  return PACKAGED ? join(PACKAGE_ROOT, "core", "coach", "bin", name) : join(root, ".coach", "bin", name);
}

function findRoot(cwd: string): string | undefined {
  let dir = cwd;
  for (;;) {
    if (existsSync(join(dir, ".coach", "config.toml"))) return dir;
    const up = normalize(join(dir, ".."));
    if (up === dir) return undefined;
    dir = up;
  }
}

function relToRoot(root: string, cwd: string, raw: string): string | undefined {
  let p = raw.trim().replace(/^@/, "");
  if (p === "~") p = homedir(); else if (p.startsWith("~/")) p = join(homedir(), p.slice(2));
  const abs = normalize(isAbsolute(p) ? p : join(cwd, p));
  const rel = relative(root, abs);
  if (!rel || rel.startsWith("..") || isAbsolute(rel)) return undefined;
  return rel.split(sep).join("/");
}

function loadState(root: string): { state: State; corrupt: boolean } {
  const path = join(root, ".coach", "state.json");
  if (!existsSync(path)) return { state: { mode: "coach" }, corrupt: false };
  const s = readJson<State>(path);
  if (!s || (s.mode !== "coach" && s.mode !== "old-school")) return { state: { mode: "coach" }, corrupt: true };
  return { state: s, corrupt: false };
}

function decide(root: string, cwd: string, kind: "write" | "shell", paths: string[], command: string): string | undefined {
  const policy = readJson<Policy>(join(root, ".coach", "policy.json")) ?? {
    protect_always: [".coach/state.json", ".coach/policy.json", ".coach/bin/**"],
    user_only: ["coach\\.py\\s+(mode|set)\\b"],
  };
  const { state, corrupt } = loadState(root);
  const check = (rel: string): string | undefined => {
    if (matchesAny(rel, policy.protect_always)) return MSG_STATE;
    const solution = matchesAny(rel, policy.solution_globs) && !matchesAny(rel, policy.test_globs);
    if (solution && corrupt) return MSG_CORRUPT;
    if (solution && state.mode === "old-school") return MSG_OLD_SCHOOL;
    return undefined;
  };
  if (kind === "write") {
    for (const p of paths) {
      const rel = relToRoot(root, cwd, p);
      const reason = rel !== undefined ? check(rel) : undefined;
      if (reason) return reason;
    }
    return undefined;
  }
  for (const pat of policy.user_only ?? []) if (new RegExp(pat).test(command)) return MSG_USER_ONLY;
  if (!WRITE_MARKERS.test(command)) return undefined;
  for (let tok of command.split(/\s+/)) {
    tok = tok.replace(/^['"<>&|;(]+/, "").replace(/['";)&|]+$/, "");
    if (!tok || tok.startsWith("-")) continue;
    const rel = relToRoot(root, cwd, tok);
    const reason = rel !== undefined ? check(rel) : undefined;
    if (reason) return reason;
  }
  return undefined;
}

function statusText(root: string): string {
  const { state } = loadState(root);
  const c = state.current ?? {};
  if (!c.year || !c.day) return `AoC · ${state.mode}`;
  const part = c.part ?? 1;
  const key = `${c.year}/${String(c.day).padStart(2, "0")}`;
  const h = state.days?.[key]?.hints?.[String(part)];
  return `AoC ${c.year}·D${String(c.day).padStart(2, "0")}·P${part} · ${h === undefined ? "no hints" : "L" + h} · ${state.mode}`;
}

export default function (pi: ExtensionAPI) {
  const py = async (root: string, args: string[]) => {
    const r = await pi.exec(PYTHON, [script(root, "coach.py"), ...args], { cwd: root, timeout: 15_000 });
    return { ok: r.code === 0, out: (r.stdout || r.stderr || "").trim() };
  };
  const refresh = (ctx: any, root: string) => { if (ctx.hasUI) ctx.ui.setStatus("aoc-coach", statusText(root)); };
  const notify = (ctx: any, msg: string, level: "info" | "warning" = "info") => {
    if (ctx.hasUI) ctx.ui.notify(msg, level); else console.log(msg);
  };

  pi.on("session_start", (_event, ctx) => {
    const root = findRoot(ctx.cwd);
    if (root) refresh(ctx, root);
  });

  pi.on("before_agent_start", async (event: any, ctx) => {
    const root = findRoot(ctx.cwd);
    if (!root) return;
    const r = await py(root, ["session-start", "--harness", "pi"]).catch(() => ({ ok: false, out: "" }));
    let text = "";
    if (r.ok) { try { text = JSON.parse(r.out).hookSpecificOutput.additionalContext; } catch { text = r.out; } }
    if (!text) text = `AoC Coach: ${statusText(root)} (python3 unavailable: coach scripts are off; follow AGENTS.md)`;
    if (event?.systemPromptOptions?.sections) event.systemPromptOptions.sections.aoc_coach = text;
    refresh(ctx, root);
  });

  pi.on("tool_call", (event: any, ctx) => {
    const root = findRoot(ctx.cwd);
    if (!root) return undefined;
    const name = String(event.toolName);
    let reason: string | undefined;
    if (name === "edit" || name === "write") {
      const p = event.input?.path;
      reason = typeof p === "string" ? decide(root, ctx.cwd, "write", [p], "") : undefined;
    } else if (name === "bash") {
      const cmd = event.input?.command;
      reason = typeof cmd === "string" ? decide(root, ctx.cwd, "shell", [], cmd) : undefined;
    }
    if (reason) return { block: true, reason };
    return undefined;
  });

  pi.on("agent_end", (_event, ctx) => {
    const root = findRoot(ctx.cwd);
    if (root) refresh(ctx, root);
  });

  pi.registerCommand("coach", {
    description: "AoC Coach: mode <coach|old-school> · set <key> <value> · day <year> <day> · part <n> · status · report <progress> · doctor",
    handler: async (args: string, ctx: any) => {
      const root = findRoot(ctx.cwd);
      if (!root) return notify(ctx, "AoC Coach isn't installed in this repo (.coach/ not found).", "warning");
      const argv = (args || "status").trim().split(/\s+/);
      const r = await py(root, argv);
      notify(ctx, r.out || (r.ok ? "done" : "failed"), r.ok ? "info" : "warning");
      refresh(ctx, root);
    },
  });

  pi.registerCommand("hint", {
    description: "Ask AoC Coach for the next hint rung (or /hint 2, /hint pseudocode, /hint <question>)",
    handler: async (args: string, ctx: any) => {
      const root = findRoot(ctx.cwd);
      if (root) refresh(ctx, root);
      pi.sendUserMessage(`Use the coach-hint skill. ${args?.trim() ? "Request: " + args.trim() : "Give me the next rung."}`, { deliverAs: "followUp" });
    },
  });
}
