# 04 — Specializing AoC Coach for Pi, Codex CLI and Claude Code

Research date: 2026-11-28. This builds on [01-harnesses.md](./01-harnesses.md) and doesn't repeat it. Sources are official docs or source code. Versions checked: **pi 1.7.0, codex-cli 0.172.0, Claude Code 2.1.331**. Claims marked *(source)* come from reading the code rather than the docs. Claims marked *(verify)* are inferences that need a quick test.

## TL;DR

| | Pi | Codex CLI | Claude Code |
|---|---|---|---|
| Rules | `AGENTS.md`, checked before `CLAUDE.md`. Only the first match per directory loads, so nothing loads twice | `AGENTS.md` | `CLAUDE.md` containing `@AGENTS.md` |
| Skills | `.agents/skills` read natively | `.agents/skills` read natively | Needs the `.claude/skills` symlink |
| Best per-harness lever | **Project TS extension** (`.pi/extensions/`): blocks tool calls, injects context per turn, adds `/commands`, status bar, widgets, custom tools, can remove tools | **`.codex/hooks.json`** plus a **permission profile in project `config.toml`** (OS sandbox) | **`.claude/settings.json`**: hooks, `permissions.deny`, `statusLine`, `outputStyle`, optional sandbox. Plus a custom output style and a read-only subagent |
| Enforced from the repo alone | Yes, inside Pi's own tool layer. **No OS sandbox**, so writes through bash are only caught by a heuristic unless bash is turned off | Hooks (after a one-time `/hooks` trust) plus an OS-level profile (Seatbelt) for static paths | Hooks plus deny rules (work even before the folder is trusted) plus optional OS sandbox |
| Mode can change mid-session | Yes. The extension re-reads state on every call | Yes, through the hook. The OS profile is fixed at launch | Yes, through the hook. Deny rules and sandbox are fixed |
| Custom status | `ctx.ui.setStatus()` / `setWidget()` | Built-in items only. A custom provider must be an MCP tool *(source)* | `statusLine` command in project settings |

**Key result: Claude Code and Codex accept the same hook I/O shape** (`hookSpecificOutput.permissionDecision: "deny"`, `additionalContext`, exit code 2). Pi's extension can `import` the same module directly. So one zero-dependency `guard.mjs` covers all three.

---

## 1. Pi (verified project identity)

**Identity:** Mario Zechner's `badlogic/pi-mono` has moved to **[github.com/earendil-works/pi](https://github.com/earendil-works/pi)** (the old URL redirects). The npm package is now **`@earendil-works/pi-coding-agent`** (v1.7.0, binary `pi`). The site is [pi.dev](https://pi.dev). Legacy `@mariozechner/*` imports still map to the same modules ([extensions.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md#available-imports)). By design, Pi "skips features like sub-agents and plan mode" and has **no permission prompts and no built-in sandbox** ([README](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/README.md), [security.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/security.md)).

### Config locations ([configuration.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/configuration.md))
| Global (`~/.pi/agent/`) | Project (`.pi/`) |
|---|---|
| `settings.json`, `extensions/`, `skills/`, `prompts/`, `themes/`, `AGENTS.md`, `SYSTEM.md`/`APPEND_SYSTEM.md`, `mcp.json`, `trust.json` | `settings.json`, `extensions/`, `skills/`, `prompts/`, `themes/`, `SYSTEM.md`/`APPEND_SYSTEM.md`, `mcp.json` |

- Project settings override user settings. **Resource lists are combined, not replaced** ([settings.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/settings.md)).
- **Project trust:** everything under `.pi/`, and project `.agents/skills`, loads only after trust. `AGENTS.md`/`CLAUDE.md` load **even without trust**. Trust decisions are stored in `~/.pi/agent/trust.json`, and the closest ancestor decision applies ([security.md#project-trust](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/security.md#understand-project-trust)). *Note:* if a parent folder is trusted, every repo under it (including a new AoC repo) loads its extensions without asking.

### Context files
For each directory from the agent dir and cwd up through its parents, Pi takes the **first** match in this order: `AGENTS.override.md`, `AGENTS.md`, `AGENTS.MD`, `CLAUDE.md`, `CLAUDE.MD` ([resource-loader.ts](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/src/core/resource-loader.ts) *(source)*). So `AGENTS.md` plus a `CLAUDE.md` that imports it **is not loaded twice** in Pi. Pi doesn't expand `@AGENTS.md` imports, but it never reads that CLAUDE.md anyway. `.pi/APPEND_SYSTEM.md` adds project text to the system prompt (needs trust).

### Skills ([skills.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md))
- Implements the Agent Skills spec. Scans `.pi/skills/` and **`.agents/skills/`** (from cwd up to the repo root) plus `~/.agents/skills/`. **No symlink needed.**
- Invoked as `/skill:name args`. Honors `disable-model-invocation: true`. Doesn't enforce name == folder, but keep them equal for portability.

### Prompt templates ([prompt-templates.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/prompt-templates.md))
`.pi/prompts/hint.md` becomes `/hint`. Supports `description` and `argument-hint` frontmatter, plus `$1`, `$@` and `${1:-default}`. Static text only. Use an extension command when the command needs to change state.

### Extension API ([extensions.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md))
An extension is a TS/JS file loaded in-process with no build step: `.pi/extensions/*.ts` or `.pi/extensions/<name>/index.ts`. It exports `default function (pi: ExtensionAPI)`. It can import only host-provided packages (`@earendil-works/pi-coding-agent`, `pi-tui`, `pi-ai`, `typebox`) and Node built-ins, so **no npm install is needed**.

| Capability | API | Use for AoC Coach |
|---|---|---|
| Block or rewrite tool calls | `pi.on("tool_call")` returns `{block:true, reason}`. `event.input` can be changed in place. `isToolCallEventType("write"\|"edit"\|"bash", e)` narrows the type | Old-school mode: block `write`/`edit` on solution paths. Run a heuristic check on `bash` commands. See the [protected-paths.ts](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/examples/extensions/protected-paths.ts) example |
| Add or remove tools | `pi.setActiveTools(names)`, or `defaultTools: ["-write","-edit"]` in `.pi/settings.json` | **Strongest Pi lever.** In old-school mode, drop `write`/`edit` (and optionally `bash`) so the model never sees them. Offer a `coach_run_examples` tool in place of raw bash |
| Context per turn | `pi.on("before_agent_start")` returns `message` and/or edits `systemPromptOptions.sections` | Inject `mode=old-school, day=7, hint=L2` each turn. Pi patches only the changed section, so the cache stays warm |
| Intercept input | `pi.on("input")` returns `transform` / `handled` | Handle `::mode old-school` locally with no LLM call. Rewrite "just give me the answer" |
| Slash commands | `pi.registerCommand("hint", {handler, getArgumentCompletions})` | `/hint`, `/coach mode old-school`, `/day 7`. These are **user-only by construction** |
| Custom tools | `pi.registerTool({name, parameters: Type.Object(...), execute, renderCall, renderResult})` | `render_grid` (coloured ASCII grid in the TUI), `coach_run_examples`, `log_attempt` |
| Status bar / widgets | `ctx.ui.setStatus(id, text)`, `setWidget(id, lines, {placement})`, `setFooter`, `setHeader`, `setTitle`, `notify`, `confirm`, `select`, `ui.custom` overlays | Status: `AoC D7·p2 · hint L2 · OLD-SCHOOL`. A widget above the editor shows the current hint ladder. Use **`setStatus` rather than `setFooter`**, which would replace the user's own footer |
| Display-only transforms | `pi.registerMarkdownTransformer`, `registerMessageRenderer` | Highlight grids or spoiler-fold blocks without changing model context |
| Session state | Tool-result `details` (branch-aware), `pi.appendEntry()` | Per-session hint history. The source of truth stays `.coach/state.json` |
| Themes | `.pi/themes/*.json`, `"theme"` in settings ([themes.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/themes.md)) | Optional festive theme. **Don't set `theme` in project settings**, because it overrides the learner's preference |
| Packages | `package.json` `pi` key: `extensions/skills/prompts/themes`. Install with `pi install npm:…\|git:…\|./path`. `-l` writes to `.pi/settings.json` ([packages.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/packages.md)) | Later, publish `aoc-coach` as a Pi package. For v1, plain `.pi/extensions/` files leave no global footprint |

Other useful examples: `plan-mode/` (complete mode toggle using `setActiveTools` plus status plus widget), `status-line.ts`, `permission-gate.ts`, `input-transform.ts`, `pirate.ts` (changes the system prompt per turn), `todo.ts` (branch-aware state) — [examples/extensions](https://github.com/earendil-works/pi/tree/main/packages/coding-agent/examples/extensions).

**Limits:** Pi has no OS sandbox. Bash can write anywhere unless the extension blocks the call or removes the tool. Project trust is a loading gate, not a security boundary.

---

## 2. Codex CLI

### Project `.codex/config.toml` ([config-advanced](https://learn.chatgpt.com/docs/config-file/config-advanced))
- Codex loads every `.codex/config.toml` from the project root down to cwd. **Only trusted projects load it.** Trust decisions are written to `~/.codex/config.toml` as `[projects."<path>"] trust_level`, and an ancestor's trust applies to subfolders *(source: [loader/mod.rs](https://github.com/openai/codex/blob/main/codex-rs/config/src/loader/mod.rs))*.
- **Keys ignored in project config** (hard-coded `PROJECT_LOCAL_CONFIG_DENYLIST`): `openai_base_url`, `chatgpt_base_url`, `model_provider(s)`, `notify`, **`profile`, `profiles`**, `otel`, and a few others *(source)*. **`default_permissions`, `[permissions.*]`, `[hooks]`, `developer_instructions`, `skills.config`, `mcp_servers`, `plugins.*`, `tui.*` are *not* on the list, so a project file can set them.** The docs don't state this outright; it is confirmed from source.
- **Profiles** (`codex --profile x`) now live in `~/.codex/x.config.toml` and **can't be selected from a project**. So profiles are not a project lever.

### Permission profiles: OS-enforced, settable in the project ([permissions](https://learn.chatgpt.com/docs/permissions))
```toml
# .codex/config.toml (project)
default_permissions = "aoc-coach"
[permissions.aoc-coach]
extends = ":workspace"
[permissions.aoc-coach.filesystem.":workspace_roots"]
"." = "write"
".coach" = "read"            # agent can't flip its own mode
"inputs" = "deny"            # optional: puzzle inputs unreadable/unwritable
"**/solution*" = "read"      # static protection (all modes)
```
- Levels are `read`, `write` and `deny`. **`deny` also blocks reads**, so use `read` to protect solution files. Glob `deny` works on every platform. Glob `read`/`write` are "less portable" on Linux. Globs are snapshotted when each sandboxed process starts.
- Enforced by Seatbelt on macOS and by bubblewrap plus seccomp on Linux. This **covers shell writes**. `apply_patch` is checked against the same filesystem policy *(source, [permissions.rs](https://github.com/openai/codex/blob/main/codex-rs/core/src/config/permissions.rs); verify with a test)*.
- **Never combine with `sandbox_mode`.** If any loaded layer sets `sandbox_mode` or `--sandbox`, profiles are ignored. The profile is fixed at launch, so use it only for *always-on* rules. Mode-dependent rules go in hooks.

### Hooks ([hooks](https://learn.chatgpt.com/docs/hooks))
- Configured in `.codex/hooks.json` or `[hooks]` in project `config.toml`. Use one per layer. Project hooks load only in trusted projects, **and each hook must be trusted by hash with `/hooks`**. Any edit to the hook means trusting it again.
- Events: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `Pre/PostCompact`, `Stop`, `SubagentStart/Stop`, `SessionEnd`, `Pre/PostModelRequest`, `Interrupt`.
- `PreToolUse` matcher regex: shell and `exec_command` match as **`Bash`**; `apply_patch` matches as **`apply_patch|Edit|Write`**; MCP tools match as `mcp__server__tool`. The patch text is in `tool_input.command`, so the guard parses the `*** Add File:` / `*** Update File:` / `*** Delete File:` / `*** Move to:` lines.
- Deny with `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"…"}}` or with exit 2. `UserPromptSubmit` and `SessionStart` accept plain stdout or `additionalContext` (about 2.5k tokens max). **This is the same shape Claude Code uses.**
- There is no project-dir env var, and hooks run in the session cwd. Resolve paths with `git rev-parse --show-toplevel`.
- The docs say: "a useful guardrail, not a complete enforcement boundary."

### Skills, commands, persona, subagents
- Skills come from `.agents/skills` natively and are invoked with `$aoc-hint` or `/skills`. Mark a skill user-only with `agents/openai.yaml` → `policy.allow_implicit_invocation: false`. Disable unwanted global skills per project with `[[skills.config]] name="…" enabled=false` ([config-reference](https://learn.chatgpt.com/docs/config-file/config-reference)).
- **There are no custom slash commands.** Custom prompts are deprecated in favour of skills ([custom-prompts](https://developers.openai.com/codex/custom-prompts)). For deterministic user-only actions, have the `UserPromptSubmit` hook parse a prefix such as `::mode old-school`.
- **There are no output styles.** Put the persona in `AGENTS.md` and add a short project `developer_instructions = "…"`. Avoid `model_instructions_file`, which replaces Codex's built-in prompt.
- Subagents: `.codex/agents/aoc-reviewer.toml` with `default_permissions = ":read-only"`. Don't use `sandbox_mode` there, so it doesn't clash with the profile *(verify)*.
- `AGENTS.override.md` replaces `AGENTS.md` per directory in Codex **and Pi**, but Claude ignores it. Don't use it for coaching modes.

### Status line
`tui.status_line` takes only built-in item IDs. One of them, **`permissions`, shows the active profile name**, so naming the profile `aoc-coach` (or `aoc-old-school`) shows the mode for free. A custom provider exists as `tui.status_line_provider = { server = "…", tool = "…" }`, backed by an MCP tool. It is undocumented *(source: [config/types.rs](https://github.com/openai/codex/blob/main/codex-rs/config/src/types.rs))*, so it is phase 2 at most.

### Plugins ([build plugins](https://developers.openai.com/codex/plugins/build))
Use a root `plugin.json` (Agent Plugins) or `.codex-plugin/plugin.json`, a repo marketplace at `.agents/plugins/marketplace.json`, and enable it per project with `[plugins."aoc-coach@local-repo"] enabled = true`. **Plugin hooks run only for plugins installed manually in Codex desktop.** Installed copies are cached in `~/.codex/plugins/cache/`. For a repo that already ships `.agents/skills` and `.codex/hooks.json`, a plugin adds nothing. **Skip it for v1.**

**What the repo alone can enforce in Codex:**
- After trusting the folder plus `/hooks`: mode-aware blocking of `apply_patch` and `Bash`.
- After trusting the folder only: OS-level read-only solution globs and an unwritable `.coach/`.
- Without trust: nothing except `AGENTS.md` and skills.

---

## 3. Claude Code

### Project-level building blocks
- **Hooks** in `.claude/settings.json` ([hooks](https://code.claude.com/docs/en/hooks)):
  - `PreToolUse` with matcher `Edit|Write|MultiEdit|NotebookEdit|Bash` denies with the JSON shape above or exit 2. Exit 2 wins even when the JSON says allow.
  - `UserPromptSubmit` returns `hookSpecificOutput.additionalContext` (10k chars max; write it as facts, not commands).
  - `SessionStart` (matchers `startup|resume|clear|compact|fork`) injects the learner profile.
  - `${CLAUDE_PROJECT_DIR}` is exported to hooks and doesn't change inside worktrees.
  - Exec form (`"command":"node","args":[…]`) avoids quoting problems.
- **`permissions.deny`** (e.g. `Edit(/inputs/**)`, `Read(/inputs/**)`) is static, applies before trust, and also covers Bash redirects. **`sandbox.enabled` plus `sandbox.filesystem.denyWrite`** is OS-level for Bash. Every key can be set at project scope ([settings-reference](https://code.claude.com/docs/en/settings-reference)). Both are fixed for the session, so use them only for always-on rules.
- **Output style** ([output-styles](https://code.claude.com/docs/en/output-styles)): `.claude/output-styles/aoc-coach.md` with `name`, `description` and `keep-coding-instructions: true`, selected with `"outputStyle": "aoc-coach"` (case-sensitive). **A style can't inherit Learning.** Copy what you want from it (`★ Insight` blocks, the "Learn by Doing" request) and change one rule: the `TODO(human)` slots cover *all* puzzle logic, not just a few lines. Styles don't apply to subagents (only to forks). `/output-style` writes to `settings.local.json`. Style files are read at startup.
- **Status line** ([statusline](https://code.claude.com/docs/en/statusline)): `statusLine: {type:"command", command:"node \"$CLAUDE_PROJECT_DIR\"/.coach/bin/statusline.mjs", refreshInterval: 5}`. It receives `workspace.project_dir`, `output_style.name` and more on stdin. The project value **replaces the user's global status line only in this repo**.
- **Subagent** `.claude/agents/aoc-reviewer.md`: `tools: Read, Grep, Glob`, `permissionMode: plan`, and optional per-agent `hooks`. Copilot CLI loads it too. Alternative: `"agent": "aoc-coach"` starts the main thread *as* a subagent with a restricted tool list (static).
- **User-only mode switch:** a skill with `disable-model-invocation: true` whose body runs `` !`node .coach/bin/coach.mjs mode $ARGUMENTS` `` as dynamic context. The command runs when the *user* invokes the skill, not when the model decides to. Keep this Claude-only skill in `.claude/skills-local/`, not in the shared `.agents/skills`, because `` !`cmd` `` isn't in the spec. A `UserPromptSubmit` parse of `::mode …` gives the same result in Codex.

### Plugin and mod option
- Plugin layout: `.claude-plugin/plugin.json` plus `skills/`, `agents/`, `hooks/hooks.json`, `output-styles/`, `themes/`, `monitors/`, `bin/`, `.mcp.json` ([manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference), [components](https://code.claude.com/docs/en/plugins/components)). `force-for-plugin: true` turns a plugin output style on automatically.
- **Plugin agents ignore `permissionMode`, `hooks` and `mcpServers`.** Plugins can't ship `permissions.deny` or sandbox rules.
- **Mods** ([create a mod](https://code.claude.com/docs/en/plugins/mods/create)) are plugins whose `hooks/hooks.json` has `modules: ["./register.ts"]`. They are the Claude counterpart of a Pi extension: `tool.call` gates, `command.run`, and `ui.render` changes to the spinner or prompt area. They need v2.1.287 or later and a plugin, and are turned off by `disableAllHooks` or `--safe-mode`.
- Install scopes ([install](https://code.claude.com/docs/en/plugins/install)): project scope writes `enabledPlugins` to `.claude/settings.json`, **but every collaborator still has to run `claude plugin install … --scope project`**. Adding a marketplace from the shell is **recorded in user settings even with `--scope project`**. Files are cached in `~/.claude/plugins/`.

**Project vs plugin tradeoff:**

| | Project `.claude/` | Plugin |
|---|---|---|
| Install | None; ships with the repo | Marketplace add plus install, run by each person |
| Hard enforcement | Hooks, `permissions.deny`, sandbox, subagent `permissionMode`/hooks | Hooks only |
| UI | `statusLine` | Mods (spinner, panes, commands), themes, monitors |
| Global footprint | None | Marketplace registration and cache under `~/.claude/plugins` |
| Updates | Copy the toolkit again | Versioned |

**Recommendation:** use project `.claude/` for v1. If you want mod UI later, load it per session with `claude --plugin-dir .coach/claude-mod`, wrapped in a `coach claude` launcher. That has no install and no global registration.

---

## 4. Concrete specialization (one guard, three thin adapters)

```
<learner-repo>/
├── AGENTS.md                         # canonical coach rules (all three)
├── CLAUDE.md                         # "@AGENTS.md" + 2 Claude-only lines
├── .agents/skills/aoc-*/SKILL.md     # canonical skills (Pi + Codex native)
├── .coach/
│   ├── state.json                    # {"mode":"coach|old-school","day":7,"part":2,"hint":2,"lang":"go"}  (gitignored)
│   ├── profile.md                    # learner profile (SessionStart / session_start)
│   ├── policy.json                   # globs: solution files per language, inputs/, puzzle text
│   └── bin/
│       ├── guard.mjs                 # ONE policy engine: export decide(); CLI for hooks
│       ├── coach.mjs                 # `mode`, `day`, `hint` subcommands; prints turn context
│       └── statusline.mjs            # Claude statusLine (reads state.json)
├── .pi/
│   └── extensions/aoc-coach/index.ts # imports ../../../.coach/bin/guard.mjs
├── .codex/
│   ├── config.toml                   # default_permissions="aoc-coach" profile, developer_instructions,
│   │                                 # tui.status_line incl. "permissions", skills.config disables
│   ├── hooks.json                    # PreToolUse(apply_patch|Bash), UserPromptSubmit, SessionStart → .coach/bin
│   └── agents/aoc-reviewer.toml      # default_permissions=":read-only"
└── .claude/
    ├── settings.json                 # hooks → .coach/bin, permissions.deny (inputs), statusLine, outputStyle
    ├── skills -> ../.agents/skills
    ├── output-styles/aoc-coach.md
    └── agents/aoc-reviewer.md        # tools: Read, Grep, Glob; permissionMode: plan
```

**`guard.mjs` contract** (Node ≥18, no dependencies; Pi needs Node ≥22.19 anyway):
- Module form: `decide({harness, tool, paths[], command}, state, policy) → {allow, reason}`.
- CLI form: `node guard.mjs --event pre-tool|prompt|session --harness claude|codex` reads stdin and normalizes it:
  - Claude: `tool_input.file_path` / `notebook_path` / `command`.
  - Codex: `tool_input.command`, parsing the patch headers when `tool_name` is `apply_patch`.
  - Output: the shared `hookSpecificOutput` JSON plus exit 2 on deny.
- Pi `tool_call` calls `decide` in-process with `event.input.path` / `.command`.
- Rules:
  - Always deny agent writes to `.coach/**` and `inputs/**`.
  - In `old-school` mode, also deny solution globs and, heuristically, Bash `>`, `tee`, `sed -i`, `cp`/`mv` onto them.
  - Fail closed when `state.json` exists but can't be parsed.
- `prompt` event:
  - A prompt that starts with `::mode X` / `::day N` / `::hint N` updates the state file. This path is user-only by definition.
  - Every other prompt gets a one-line context reply: `AoC Coach: mode=old-school day=7 part=2 hint=L2`.

**Mode switching, user-only on every harness:**

| Harness | How the user switches mode |
|---|---|
| Pi | `/coach mode old-school` (extension command; also calls `setActiveTools` to drop `write`/`edit`) |
| Codex | `::mode old-school`, parsed by the `UserPromptSubmit` hook |
| Claude | `::mode old-school` (same hook), or the `/coach-mode` skill using `` !`cmd` `` |

In every case the guard blocks the agent from editing `state.json` itself.

**What each harness enforces:**
- **Pi:** tool layer only. Removing tools is the strongest lever. Bash is covered only by the heuristic unless bash is removed and replaced with `coach_run_examples`.
- **Codex:** the hook gives mode-aware blocking. The OS profile gives always-on read-only solutions and `.coach/` (if you want solutions protected in coach mode too), and it stops shell writes.
- **Claude:** the hook gives mode-aware blocking. `permissions.deny` and the optional sandbox give always-on protection for `inputs/` and `.coach/`. Sandbox `denyWrite` stops shell writes.
- **All three:** tone and "no spoilers in chat" stay instruction-only (01 §6).

---

## 5. Global config that leaks into other sessions

Typical sources of leakage from a developer's global setup, and how to keep the toolkit fully repo-local:

| Harness | Leak or interference | Mitigation |
|---|---|---|
| **All** | Skills in `~/.agents/skills/` (often dozens). Pi and Codex load them in *every* repo, the AoC repo included | Codex: add `[[skills.config]] name="…" enabled=false` in the project `.codex/config.toml` (better in a gitignored local layer, since the names are user-specific). Pi: `pi config --local` writes project overrides that disable discovered resources ([packages.md](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/packages.md#select-package-resources)). Never write coach skills to `~/.agents` |
| Pi | Global extensions and packages (some set a footer), `~/.pi/agent/AGENTS.md`. Trust on a parent folder auto-loads repo extensions | Use `setStatus`/`setWidget`, not `setFooter`/`setHeader`. Don't `pi install` anything globally. Keep everything in `.pi/extensions` (loaded in place). Don't set `theme` or `defaultTools` globally |
| Codex | A global `~/.codex/hooks.json` (e.g. SessionStart hooks from other tools) runs alongside the project hooks, which is harmless. Trust and hook-hash approvals are written to `~/.codex/config.toml` (scoped by path, unavoidable). Plugins would cache into `~/.codex/plugins/` | No plugin for v1. Never add `sandbox_mode` anywhere, because it silently disables the profile. Keep profiles in the project file, not in `~/.codex/*.config.toml` |
| Claude | User plugins (`mattpocock-skills` with `tdd`/`prototype`, which push toward writing code), `~/.claude/skills`, a global SessionStart hook and status line all appear in AoC sessions | Put the project `statusLine`/`outputStyle` in `.claude/settings.json`; it overrides user values in this repo only. Disable conflicting user plugins per repo with `"enabledPlugins": {"mattpocock-skills@claude-plugins-official": false}` in **`.claude/settings.local.json`** (gitignored, user-specific). Avoid marketplace or plugin installs, which register in user settings and `~/.claude/plugins`. Use `--plugin-dir` for any mod |

**Rule for the toolkit:** it writes only inside the repo. The only global writes it causes are the trust records each harness keeps itself (`~/.pi/agent/trust.json`, `[projects]` in `~/.codex/config.toml`, Claude's trust store). A `scripts/doctor` should list the global skills, plugins and hooks that will also be active, and suggest local disables. It should never edit global files.
