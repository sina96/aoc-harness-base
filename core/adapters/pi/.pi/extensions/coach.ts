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
// Writes hidden inside an inline script (python -c, node -e): their targets can't be parsed, so every word is checked.
const SCRIPT_WRITES = /\b(?:open\([^)]*['"][wa]|writeFile|write_text|WriteFile|fs\.write)/;
const QUOTED = /'([^'\s]+)'|"([^"\s]+)"/g; // string literals inside such a script
// Commands whose every operand is written, and commands that copy or move sources into a destination.
const WRITE_CMDS = new Set(["rm", "touch", "truncate", "tee", "mkdir"]);
const COPY_CMDS = new Set(["cp", "mv", "install", "ln", "rsync"]);
const WRAPPERS = new Set(["sudo", "env", "command", "exec", "nohup", "time", "xargs", "builtin", "nice"]);
const ASSIGNMENT = /^[A-Za-z_][A-Za-z0-9_]*=/;
const REDIRS = ["&>>", "&>", "<<<", "<<-", "<<", "<&", "<>", "<", ">>", ">|", ">&", ">"];
const DEV = new Set(["/dev/null", "/dev/stdout", "/dev/stderr"]);

type Tok = [kind: "word" | "op" | "redir", text: string];

/** Same as guard.shell_tokens: words, ops and redirections; quotes, comments, fd prefixes, heredoc bodies skipped. */
export function shellTokens(command: string): Tok[] {
  const toks: Tok[] = [];
  let word: string | null = null;
  const heredocs: [string, boolean][] = [];
  let wantDelim: boolean | null = null;
  let i = 0;
  const n = command.length;
  const endWord = () => {
    if (word === null) return;
    if (wantDelim !== null) { heredocs.push([word, wantDelim]); wantDelim = null; }
    else toks.push(["word", word]);
    word = null;
  };
  while (i < n) {
    const c = command[i];
    if (c === " " || c === "\t") { endWord(); i++; }
    else if (c === "\n") {
      endWord();
      toks.push(["op", ";"]);
      i++;
      for (const [delim, strip] of heredocs) {
        while (i < n) {
          let j = command.indexOf("\n", i);
          if (j < 0) j = n;
          const line = command.slice(i, j);
          i = j + 1;
          if ((strip ? line.replace(/^\t+/, "") : line) === delim) break;
        }
      }
      heredocs.length = 0;
    } else if (c === "'") {
      let j = command.indexOf("'", i + 1);
      if (j < 0) j = n;
      word = (word ?? "") + command.slice(i + 1, j);
      i = j + 1;
    } else if (c === '"') {
      let buf = "";
      i++;
      while (i < n && command[i] !== '"') {
        if (command[i] === "\\" && i + 1 < n) i++;
        buf += command[i];
        i++;
      }
      word = (word ?? "") + buf;
      i++;
    } else if (c === "\\") {
      if (i + 1 < n && command[i + 1] !== "\n") word = (word ?? "") + command[i + 1];
      i += 2;
    } else if (c === "#" && word === null) {
      const j = command.indexOf("\n", i);
      i = j < 0 ? n : j;
    } else if (c === "<" || c === ">" || (c === "&" && command.startsWith(">", i + 1))) {
      if (word !== null && /^\d+$/.test(word)) word = null; // fd number, as in 2>file
      endWord();
      const op = REDIRS.find((o) => command.startsWith(o, i))!;
      toks.push(["redir", op]);
      if (op === "<<" || op === "<<-") wantDelim = op === "<<-";
      i += op.length;
    } else if (";|&()".includes(c)) {
      endWord();
      const op = command.startsWith("&&", i) ? "&&" : command.startsWith("||", i) ? "||" : c;
      toks.push(["op", op]);
      i += op.length;
    } else { word = (word ?? "") + c; i++; }
  }
  endWord();
  return toks;
}

/** Same as guard.shell_write_targets: redirection targets and the operands of write commands. */
export function shellWriteTargets(command: string): string[] {
  const toks = shellTokens(command);
  const targets: string[] = [];
  let segment: string[] = [];
  const flush = () => {
    const words = segment;
    segment = [];
    while (words.length && (ASSIGNMENT.test(words[0]) || WRAPPERS.has(words[0]))) {
      const wrapper = WRAPPERS.has(words.shift()!);
      while (wrapper && words.length && words[0].startsWith("-")) words.shift();
    }
    if (!words.length) return;
    const cmd = words[0].split("/").pop()!;
    const args = words.slice(1);
    const operands = args.filter((a) => !a.startsWith("-"));
    if ((cmd === "sed" || cmd === "perl") && args.some((a) => a.startsWith("--in-place") || /^-[a-zA-Z]*i/.test(a))) {
      targets.push(...operands);
    } else if (cmd === "dd") {
      targets.push(...args.filter((a) => a.startsWith("of=")).map((a) => a.slice(3)));
    } else if (WRITE_CMDS.has(cmd)) {
      targets.push(...operands);
    } else if (COPY_CMDS.has(cmd)) {
      const tdir = args.slice(1).filter((_, k) => args[k] === "-t" || args[k] === "--target-directory");
      tdir.push(...args.filter((a) => a.startsWith("--target-directory=")).map((a) => a.split("=").slice(1).join("=")));
      const srcs = tdir.length ? operands.filter((o) => !tdir.includes(o)) : operands.slice(0, -1);
      const dests = tdir.length ? tdir : operands.slice(-1);
      targets.push(...dests); // the destination itself, and each source's name inside it
      for (const d of dests) for (const src of srcs) targets.push(`${d.replace(/\/+$/, "")}/${src.replace(/\/+$/, "").split("/").pop()}`);
      if (cmd === "mv") targets.push(...srcs);
    }
  };
  for (let k = 0; k < toks.length; k++) {
    const [kind, text] = toks[k];
    if (kind === "redir") {
      const nxt = toks[k + 1];
      if (nxt && nxt[0] === "word") {
        k++;
        const dup = text === ">&" && (/^\d+$/.test(nxt[1]) || nxt[1] === "-");
        if (!["<", "<<<", "<&"].includes(text) && !dup) targets.push(nxt[1]);
      }
    } else if (kind === "op") flush();
    else segment.push(text);
  }
  flush();
  if (SCRIPT_WRITES.test(command)) {
    const words = toks.filter(([kind]) => kind === "word").map(([, text]) => text);
    for (const w of words) for (const m of w.matchAll(QUOTED)) targets.push(m[1] ?? m[2]);
    targets.push(...words);
  }
  return targets.filter((t) => t && !DEV.has(t));
}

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

export function decide(root: string, cwd: string, kind: "write" | "shell", paths: string[], command: string): string | undefined {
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
  // A target that contains protected paths (rm -rf .coach) is protected too.
  const prefixes = (policy.protect_always ?? []).map((g) => g.split(/[*?[]/)[0]);
  for (const tok of shellWriteTargets(command)) {
    const rel = relToRoot(root, cwd, tok);
    if (rel === undefined) continue;
    if (prefixes.some((pre) => pre.startsWith(rel.replace(/\/+$/, "") + "/"))) return MSG_STATE;
    const reason = check(rel);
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
