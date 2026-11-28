# 01 — Packaging an AoC "tutor" across agent harnesses

Research date: 2026-11-28. Sources are official docs unless marked *(3rd-party)*. Harness docs change fast. Re-check any path marked "verify" before relying on it.

## TL;DR

- **Shared now:** `AGENTS.md` (always-on rules) and Agent Skills (`SKILL.md` folders). Almost every harness reads both. **`.agents/skills/`** is the cross-client skill folder. Claude Code is the main exception: it only scans `.claude/skills/`, so a symlink covers it.
- **Not shared:** hooks, permissions, modes/agents and output styles all use a different format in each harness. Agent Plugins 1.0 (Aug 2026) standardizes only skills and MCP. You need one shared guard script plus a thin config file per harness that calls it.
- **Hard enforcement:** possible in Claude Code, Codex CLI, OpenCode, Copilot CLI, Cursor and Gemini CLI, via hooks and/or permission rules. Only **Claude Code (sandbox) and Codex (permission profiles)** enforce at the OS level, which also covers writes made through shell commands (`echo > file`). Everything else (AGENTS.md, skills, output styles, agent prompts) is *instruction only*.
- **MCP** works everywhere. It is a good portable home for *stateful tutor tools* (hint ladder, puzzle fetch, grid render), but it cannot stop the agent from using its own built-in write tools.
- Advent of Code's own FAQ says "Should I use AI to solve Advent of Code puzzles? No." It also asks people not to commit puzzle text or inputs ([adventofcode.com/about](https://adventofcode.com/about)). A tutor-not-solver base fits that, and inputs should be gitignored.

---

## 1. Claude Code

| Feature | Facts | Source |
|---|---|---|
| **CLAUDE.md** | Loaded from the cwd and every directory above it, plus subdirectories on demand. `@path` imports (relative to the importing file, max 4 hops). `.claude/rules/*.md` holds path-scoped rules (`paths:` frontmatter). Keep each file under ~200 lines. | [memory](https://code.claude.com/docs/en/memory) |
| **AGENTS.md** | Read natively since v2.1.277, but **only if there is no CLAUDE.md** (default `claude-md-or-agents-md`). With both files present, use `@AGENTS.md` inside CLAUDE.md (no double load) or `ln -s AGENTS.md CLAUDE.md`. Claude Code does **not** read anything under `.agents/`. | [memory#agents-md](https://code.claude.com/docs/en/memory) |
| **Skills** | `.claude/skills/<name>/SKILL.md` (project), `~/.claude/skills/`, plugin `skills/`. Follows the [Agent Skills](https://agentskills.io) standard, plus extensions: `disable-model-invocation`, `user-invocable`, `allowed-tools`/`disallowed-tools`, `context: fork` + `agent`, `hooks`, `paths`, `model`, `effort`, `argument-hint`, and `` !`cmd` `` dynamic context injection. Progressive disclosure: only name and description stay in context until the skill is used. Keep SKILL.md under 500 lines. **Symlinked skill folders are supported.** No `.agents/skills` scanning (not in the docs). | [skills](https://code.claude.com/docs/en/skills) |
| **Slash commands** | Merged into skills. `.claude/commands/*.md` still works, but a skill with `disable-model-invocation: true` is the modern equivalent. | [skills](https://code.claude.com/docs/en/skills) |
| **Subagents** | `.claude/agents/*.md`. Frontmatter: `name`, `description`, `tools`, `disallowedTools`, `model`, `permissionMode` (`plan` = read-only), `skills` (preload), `hooks`, `mcpServers`, `memory`, `isolation: worktree`. | [sub-agents](https://code.claude.com/docs/en/sub-agents) |
| **Output styles** | Built-in: Default, Proactive, Concise, **Explanatory** (`★ Insight` blocks), **Learning** (Insights, plus it leaves `TODO(human)` markers for you to write the key pieces, then waits). Custom styles live in `.claude/output-styles/*.md` (frontmatter `name`, `description`, `keep-coding-instructions`). Plugins can ship them, and `force-for-plugin: true` turns one on automatically. Set with `"outputStyle"` in settings. The docs say a style is instructions only, **not enforced**. | [output-styles](https://code.claude.com/docs/en/output-styles) |
| **Hooks** | Events include `SessionStart`, `UserPromptSubmit`, `UserPromptExpansion`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `Stop`, `SubagentStart/Stop`, `PreCompact`, `InstructionsLoaded`, `FileChanged`, `PreSkillShellCommand`, and more. **`PreToolUse` with matcher `Edit\|Write` can block**: exit 2 (stderr goes to Claude) or JSON `permissionDecision: "deny"`. The path comes from `tool_input.file_path`. `UserPromptSubmit` can add `additionalContext` or block. `Stop` can force Claude to continue (exit 2 / `decision: block`). `SessionStart` can inject context. Hooks can be configured in `.claude/settings.json`, plugin `hooks/hooks.json`, or skill/subagent frontmatter. Handler types: command, http, mcp_tool, prompt, agent. | [hooks](https://code.claude.com/docs/en/hooks) |
| **Permissions** | `permissions.deny: ["Edit(./solutions/**)"]`. Deny beats allow. Edit rules cover all built-in edit tools, plus Bash `>`/`>>` redirects and `tee` targets. Project deny rules take effect even before the folder is trusted. **Sandbox** `sandbox.filesystem.denyWrite` enforces at the OS level for Bash too (Seatbelt/bubblewrap). | [permissions](https://code.claude.com/docs/en/permissions), [sandboxing](https://code.claude.com/docs/en/sandboxing) |
| **Plugins / marketplaces** | A plugin is `.claude-plugin/plugin.json` plus `skills/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `output-styles/`. A marketplace is a git repo with `.claude-plugin/marketplace.json` (`name`, `owner`, `plugins[]` with a `source`). A project's `.claude/settings.json` can declare `extraKnownMarketplaces` and `enabledPlugins` so teammates are offered the plugin. Claude Code does **not** document support for the cross-vendor Agent Plugins spec. | [plugins](https://code.claude.com/docs/en/plugins/overview), [marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) |

**Tutor implications:** use the Learning style or a custom "AoC Tutor" output style for tone, a `PreToolUse` hook plus a `deny` rule for hard protection, and a `UserPromptSubmit` hook to re-inject the current hint level every turn.

## 2. Agent Skills open standard

- Spec at [agentskills.io/specification](https://agentskills.io/specification). Anthropic created it and released it as an open standard. A skill is a folder with `SKILL.md` and optional `scripts/`, `references/` and `assets/`.
- Required frontmatter: `name` (≤64 chars, `a-z0-9-`, **must match the folder name**) and `description` (≤1024 chars, says what the skill does and when to use it). Optional: `license`, `compatibility`, `metadata` (string map), `allowed-tools` (experimental).
- Progressive disclosure: catalog (~100 tokens per skill), then body (under 5k tokens recommended), then resources loaded on demand. Validate with `skills-ref validate`.
- **Directory convention:** the implementer guide recommends clients scan `<project>/.agents/skills/` and `~/.agents/skills/` for cross-client use. Some also scan `.claude/skills/` ([adding-skills-support](https://agentskills.io/client-implementation/adding-skills-support.md)).
- Portability rule: put only spec fields in the canonical SKILL.md. Claude extensions such as `disable-model-invocation` are ignored by Claude-unaware clients, but are also honored by Cursor, VS Code Copilot and OpenCode. **Avoid** `context: fork`, `hooks` and `` !`cmd` `` in shared skills: claude.ai and the Skills API reject non-spec fields.

**Who reads which skill folder:**

| Harness | Project skill dirs | `.agents/skills`? | Source |
|---|---|---|---|
| Claude Code | `.claude/skills` | **No** (symlink needed) | [skills](https://code.claude.com/docs/en/skills) |
| Codex CLI | `.agents/skills` (cwd up to repo root), `~/.agents/skills` | **Yes (native)** | [learn.chatgpt.com/docs/build-skills](https://learn.chatgpt.com/docs/build-skills) |
| Gemini CLI | `.gemini/skills`, `.agents/skills` (alias, takes precedence) | Yes | [geminicli.com skills](https://geminicli.com/docs/cli/skills/) |
| Antigravity CLI (Gemini CLI successor) | `.agents/skills` (`.gemini/skills` must be renamed) | Yes | [antigravity migration](https://www.antigravity.google/docs/cli/gcli-migration) |
| Cursor | `.agents/skills`, `.cursor/skills`, plus `.claude/skills` and `.codex/skills` for compatibility | Yes | [cursor skills](https://cursor.com/docs/context/skills) |
| Copilot CLI | `.github/skills`, `.agents/skills`, `.claude/skills` | Yes | [CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) |
| VS Code Copilot | Copilot harness: `.github/skills`. Claude harness: `.claude/skills`. Codex harness: `.agents/skills` | Depends on harness | [vscode agent-skills](https://code.visualstudio.com/docs/copilot/customization/agent-skills) |
| OpenCode | `.opencode/skills`, `.claude/skills`, `.agents/skills` | Yes | [opencode skills](https://opencode.ai/docs/skills/) |
| Amp | `.agents/skills` (default), `.claude/skills` | Yes | [amp manual](https://ampcode.com/manual/agent-skills.md) |
| Goose | `.agents/skills` (recommended), `.goose/skills`, `.claude/skills` | Yes | [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills) |
| Windsurf / Devin Desktop | `.windsurf/skills`, `.agents/skills`, `.claude/skills` (opt-in) | Yes | [windsurf skills](https://docs.windsurf.com/windsurf/cascade/skills) |

**Agent Plugins 1.0** (Aug 2026, vendor-neutral, TSC from Amazon, Cursor, Microsoft, OpenAI, Vercel; spec at [agent-plugins.org](https://agent-plugins.org/specification)). It is a root `plugin.json` plus `skills/` plus `mcp.json`. **Hooks, rules and agents are not part of 1.0.** It ships in VS Code, Copilot CLI and the Copilot app ([GitHub changelog](https://github.blog/changelog/2026-08-12-agent-plugins-1-0-in-vs-code-copilot-cli-and-the-copilot-app)) and in Codex ([Codex plugins](https://developers.openai.com/codex/plugins/build)). It is unrelated to Claude's `.claude-plugin/plugin.json` ([Vercel KB](https://vercel.com/kb/guide/agent-plugins)). Later, this could be how skills plus the MCP server get distributed. It does not replace per-harness guard configs.

## 3. AGENTS.md

- Stewarded by the Agentic AI Foundation (Linux Foundation). Listed readers: Codex, Jules, Factory, Aider, goose, opencode, Zed, Warp, VS Code, Devin, Junie, Amp, Cursor, RooCode, Gemini CLI, Kilo Code, GitHub Copilot coding agent, Windsurf, Augment and more ([agents.md](https://agents.md)). The nearest file to the edited file wins.
- **Claude Code:** reads it natively only when no CLAUDE.md exists. The robust pattern is a `CLAUDE.md` that contains `@AGENTS.md` plus Claude-only notes, or a symlink ([memory](https://code.claude.com/docs/en/memory)).
- **Codex:** in each directory it checks `AGENTS.override.md`, then `AGENTS.md`, then any `project_doc_fallback_filenames`. Global file: `~/.codex/AGENTS.md`. Combined size cap is 32 KiB (`project_doc_max_bytes`) ([codex agents-md](https://developers.openai.com/codex/guides/agents-md)).
- **Gemini CLI:** default file is `GEMINI.md`. Set `"context": {"fileName": ["AGENTS.md","GEMINI.md"]}` in `.gemini/settings.json`. Supports `@file.md` imports ([gemini-md](https://geminicli.com/docs/cli/gemini-md/)). **Antigravity CLI** reads AGENTS.md natively.
- **Copilot CLI:** merges `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md` and **`.claude/rules/**/*.md`**. Supports `@path` imports. Watch for duplicate content if CLAUDE.md symlinks to AGENTS.md ([CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference)).
- **VS Code Copilot:** reads `.github/copilot-instructions.md`, `AGENTS.md` and `CLAUDE.md` ([overview](https://code.visualstudio.com/docs/copilot/customization/overview)).
- **Cursor:** reads `AGENTS.md`, including nested files. Native rules are `.cursor/rules/*.mdc` ([rules](https://cursor.com/docs/context/rules)).
- **OpenCode:** reads `AGENTS.md`, falls back to `CLAUDE.md` per directory, and supports an `instructions` array in config ([rules](https://opencode.ai/docs/rules/)).

**Recommendation:** make AGENTS.md canonical and short. CLAUDE.md should contain `@AGENTS.md` plus a few Claude-only lines, using an import rather than a symlink to avoid Copilot CLI loading the same text twice. Do not create GEMINI.md. Set `context.fileName` instead.

## 4. Per-harness equivalents

### OpenAI Codex CLI
- **Rules:** AGENTS.md (above).
- **Commands:** custom prompts (`~/.codex/prompts/*.md`) are **deprecated in favor of skills** ([custom-prompts](https://developers.openai.com/codex/custom-prompts)). Skills are invoked with `$name` or `/skills`. An optional `agents/openai.yaml` per skill sets `policy.allow_implicit_invocation`.
- **Subagents:** `.codex/agents/*.toml` (`name`, `description`, `model`, `sandbox_mode`, …) ([subagents](https://developers.openai.com/codex/subagents)).
- **Hooks:** on by default. Events: `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Stop`, `SessionStart/End`, `PermissionRequest`, `Pre/PostCompact`, `SubagentStart/Stop`, … Config in `.codex/hooks.json` (trusted project) or `[hooks]` in config.toml. **`PreToolUse` covers `apply_patch`**, so it can block file edits. The docs call hooks "a useful guardrail, not a complete enforcement boundary". Non-managed hooks need `/hooks` trust approval first ([hooks](https://learn.chatgpt.com/docs/hooks)).
- **Permissions (OS-enforced):** permission profiles, e.g. `[permissions.p.filesystem.":workspace_roots"] "." = "write", "src" = "read"`. Enforced by Seatbelt or bubblewrap, so **this also stops shell writes**. Beta. It conflicts with legacy `sandbox_mode`. Project config loads only in trusted projects. The docs show profiles in user/system config. Verify that a project `.codex/config.toml` can define them ([permissions](https://learn.chatgpt.com/docs/permissions.md)).
- **Plugins:** `.codex-plugin/plugin.json` (skills, `.mcp.json`). Repo marketplace at `.agents/plugins/marketplace.json`. Also supports the Agent Plugins layout ([build plugins](https://developers.openai.com/codex/plugins/build)).

### Gemini CLI, and Antigravity CLI as its successor
- **Status note:** since 2026-06-18, Gemini CLI no longer serves consumer/free tiers, which move to **Antigravity CLI (`agy`)**. Gemini CLI is still supported for paid API keys and Enterprise. Antigravity keeps Skills, Hooks, Subagents and Extensions (now "plugins"), but without full 1:1 parity ([Google blog](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/)). Treat both as one target and verify Antigravity hook and permission paths. Its workspace MCP config is `.agents/mcp_config.json` ([migration](https://www.antigravity.google/docs/cli/gcli-migration)).
- **Rules:** GEMINI.md, or AGENTS.md via `context.fileName`.
- **Commands:** `.gemini/commands/*.toml` ([custom commands](https://geminicli.com/docs/cli/custom-commands/)). Antigravity converts these into skills.
- **Hooks:** `BeforeTool`/`AfterTool`, `BeforeAgent`/`AfterAgent`, `BeforeModel`, `BeforeToolSelection`, `SessionStart`, … in `.gemini/settings.json`. **`BeforeTool` with matcher `write_file|replace` can deny** (JSON `decision: deny` or exit 2) ([hooks](https://geminicli.com/docs/hooks/)).
- **Policy engine:** TOML rules (`toolName`, `argsPattern`, `decision = "deny"`). **Workspace `.gemini/policies` currently has no effect**. User and admin policies only, so a repo can't ship one; an install script would have to copy it ([policy engine](https://geminicli.com/docs/reference/policy-engine/)).
- **Modes:** subagents and extensions (`gemini-extension.json`).

### Cursor
- **Rules:** `.cursor/rules/*.mdc` (`description`, `globs`, `alwaysApply`) plus AGENTS.md.
- **Commands:** `.cursor/commands/*.md`, and skills appear as `/skill`.
- **Custom modes:** now built from **skills**. Any skill can be run as a Custom Mode for the whole session (`icon` and `color` frontmatter) ([skills](https://cursor.com/docs/context/skills)).
- **Hooks:** `.cursor/hooks.json` with `preToolUse` (allow/deny, all tools), `beforeShellExecution`, `beforeMCPExecution`, `beforeReadFile`, `afterFileEdit`, `beforeSubmitPrompt` (can only block, `continue:false`), `stop`, … **Cursor also imports Claude Code hooks** from `.claude/settings.json` (on by default). Mapping: PreToolUse→preToolUse, UserPromptSubmit→beforeSubmitPrompt, Stop→stop. Tool names: **Edit and Write both map to Write**, Bash→Shell. Exit 2 blocks ([hooks](https://cursor.com/docs/agent/hooks), [third-party hooks](https://cursor.com/docs/reference/third-party-hooks)). So **one Claude hook config can guard Cursor too**. Test that the guard script accepts Cursor's payload.
- **Permissions:** Cursor CLI `.cursor/cli.json` with `permissions.deny: ["Write(solutions/**)"]`. The docs don't say this applies to the IDE agent ([cli permissions](https://cursor.com/docs/cli/reference/permissions)).

### GitHub Copilot (CLI, VS Code agent, cloud agent)
- **Rules:** see section 3. `.github/instructions/*.instructions.md` uses `applyTo` globs. The CLI also reads `.claude/rules`.
- **Prompts/commands:** `.github/prompts/*.prompt.md` (VS Code), and skills appear as `/skill`.
- **Custom agents** (formerly chat modes): `.github/agents/*.agent.md` with a `tools: ['read','search']` allow-list. The docs warn that "a 'do not edit' instruction alone is not a permission boundary" and that tool restriction differs by harness ([custom agents](https://code.visualstudio.com/docs/copilot/customization/custom-agents)). The CLI also loads **`.claude/agents/`**.
- **Hooks:** `.github/hooks/*.json` for the CLI and cloud agent. `preToolUse` can **deny**, and a hook that crashes or exits non-zero also denies, but a timeout lets the call through. Matchers filter on tool name only, so the script must check the path in `toolArgs` for `edit`/`create` ([hooks reference](https://docs.github.com/en/copilot/reference/hooks-configuration)). VS Code hooks are in **preview**. They read `.github/hooks/*.json` **and `.claude/settings.json`** ([vscode hooks](https://code.visualstudio.com/docs/copilot/customization/hooks)).
- **Permissions:** CLI `--deny-tool='write(path)'`. Deny beats `--allow-all`, but it is exact-path or trailing-segment match only, **no globs yet**, and it is a launch flag ([CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference)).
- **Plugins:** `copilot plugin` with marketplaces. Agent Plugins 1.0 is supported.

### OpenCode
- **Rules:** AGENTS.md, CLAUDE.md as fallback, and an `instructions[]` config array.
- **Commands:** `.opencode/commands/*.md` (`description`, `agent`, `model`, `subagent`, `$ARGUMENTS`, `` !`cmd` ``) ([commands](https://opencode.ai/docs/commands/)).
- **Agents:** `.opencode/agents/*.md` or `agents` in `opencode.json`. Modes are `primary`, `subagent` or `all`. Built-ins: Build, Plan, General, Explore. Each agent can have its own `permissions` ([agents](https://opencode.ai/docs/agents/)).
- **Permissions (enforced at the tool layer):** V2 ordered rules, last match wins: `{"action":"edit","resource":"solutions/*","effect":"deny"}`. `*` also matches `/`. They can be set per agent ([permissions](https://opencode.ai/docs/permissions/)). This is the **cleanest "tutor agent" model** of any harness.
- **Plugins/hooks:** JS/TS plugins in `.opencode/plugins/`. The V2 permission `evaluate` hook can set `effect = "deny"` ([server plugins](https://opencode.ai/docs/build/plugins/server)).

## 5. MCP as a portable layer

**Yes, for tools and state. No, for enforcement.** Every harness above supports MCP servers (stdio and streamable HTTP). Agent Plugins 1.0 and Claude, Codex and Copilot plugins can all bundle one.

Good fits:
- `get_hint(day, part, level)`: the **server** holds the hint ladder and how far the learner has unlocked. The agent can't skip ahead without the server's say-so, so the server is the gatekeeper for spoilers. This is the one way to get spoiler control that is *the same in every harness*.
- `fetch_puzzle(day)` / `fetch_input(day)`: keeps the session cookie out of the prompt, caches locally, and is polite to the site. Puzzle text and inputs must stay gitignored (AoC asks people not to redistribute them).
- `render_grid`, `run_examples(day)` (runs the learner's code against sample inputs), `log_attempt` for progress tracking.
- MCP *prompts* appear as slash commands in several clients. That is an optional extra path for commands.

Limits: an MCP server cannot block the harness's built-in `write_file`/`Edit`/shell tools. It also adds a process plus per-harness MCP config: `.mcp.json` (Claude), `config.toml` (Codex), `.gemini/settings.json` / `.agents/mcp_config.json` (Antigravity), `.cursor/mcp.json`, `.vscode/mcp.json`, `opencode.json`. **Recommendation:** make it phase 2, optional. Skills plus scripts in `scripts/` can do most of this with no server.

## 6. Compatibility matrix

Legend: **E** = enforced by the harness (deterministic) · **E-os** = OS sandbox, also covers shell writes · **I** = instruction only · **~** = partial, preview, or verify · — = none

| Capability | Claude Code | Codex CLI | Gemini CLI / Antigravity | Cursor | Copilot CLI | VS Code Copilot | OpenCode |
|---|---|---|---|---|---|---|---|
| Reads `AGENTS.md` | ✓ (no CLAUDE.md) / `@import` | ✓ | via `context.fileName` / ✓ | ✓ | ✓ | ✓ | ✓ |
| Agent Skills `SKILL.md` | ✓ `.claude/skills` | ✓ `.agents/skills` | ✓ `.agents/skills` | ✓ both | ✓ both | ✓ per harness | ✓ both |
| User-invoked commands | skills / `.claude/commands` | skills (`$`) | `.gemini/commands` TOML | `.cursor/commands`, skills | skills | `.prompt.md`, skills | `.opencode/commands` |
| Custom mode / persona | output styles, `--agent`, subagents | `.codex/agents` TOML | subagents | skill as Custom Mode | `.github/agents`, `.claude/agents` | `.agent.md` | `.opencode/agents` |
| Pre-tool hook can deny edits | **E** `PreToolUse` | **E** `PreToolUse` (apply_patch) | **E** `BeforeTool` / ~ | **E** `preToolUse` (+imports Claude hooks) | **E** `preToolUse` | **~E** preview (reads `.claude/settings.json`) | **E** plugin `evaluate` |
| Declarative path deny in repo | **E** `permissions.deny Edit(glob)` | **E-os** permission profile (~ project scope) | ~ policy engine user/admin only | ~ CLI `cli.json Write(glob)` | ~ `--deny-tool write(path)` flag, no glob | ~ `tools:` allow-list in agent | **E** `permissions` edit glob |
| Blocks shell writes (`echo >`) | **E-os** sandbox `denyWrite`, ~ redirect checks | **E-os** | — (hook on shell, heuristic) | — (hook on shell, heuristic) | — (heuristic) | — | — (heuristic) |
| Per-turn context injection | ✓ `UserPromptSubmit` | ✓ `UserPromptSubmit` | ✓ `BeforeAgent` | ✗ (block only) | ~ `userPromptSubmitted` | ~ | plugin `prompt`/`context` |
| Stop hook can force continue | ✓ | ✓ | ✓ `AfterAgent` | follow-up only | ~ `agentStop` | ~ | — |
| Tutor-tone style | **Learning/Explanatory** built-in, custom styles | I (AGENTS.md) | I | I (skill-as-mode) | I (agent) | I (agent) | I (agent prompt) |
| Plugin / bundle | `.claude-plugin` + marketplace | `.codex-plugin`, Agent Plugins | extensions → plugins | plugins, Agent Plugins | plugins, Agent Plugins | Agent Plugins | npm/local plugins |
| MCP | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

Hard limits that apply everywhere: (1) hooks see the *tool call*, not intent, so a model can print a full solution in chat without writing any file. Tutor tone stays an *instruction* problem: output style, AGENTS.md and skills, backed up by the hint server. (2) Shell writes get around Edit/Write hooks unless an OS sandbox is on (Claude sandbox, Codex profiles) or the shell hook parses commands. (3) Most project hooks only run after the user trusts the folder or approves the hooks (Codex `/hooks`, Cursor trusted workspace, Claude workspace trust).

## 7. Recommended repo layout

One canonical source plus thin adapters. Adapters are symlinks or tiny config files that all call **one guard script**.

```
base/
├── AGENTS.md                       # CANONICAL tutor rules (<150 lines): never write solution code in learner files,
│                                   # hint ladder, Socratic style, what the agent MAY write (tests/, .tutor/, notes)
├── CLAUDE.md                       # "@AGENTS.md" + Claude-only notes (use output style "AoC Tutor")
├── .agents/
│   └── skills/                     # CANONICAL skills (spec-only frontmatter; name == folder)
│       ├── aoc-start-day/          # set up day folder, fetch/cached input, restate problem in own words
│       ├── aoc-hint/               # graduated hints L0–L4; references/hint-ladder.md
│       ├── aoc-review/             # review learner's code, ask questions, no rewrites
│       ├── aoc-debug-coach/        # guide debugging with prints/tests, never patch
│       └── aoc-concepts/           # BFS/DP/intervals explainers in references/
├── tutor/
│   ├── guard/guard.py              # ONE policy engine: reads hook JSON on stdin, normalises
│   │                               # tool name + path for Claude/Codex/Gemini/Cursor/Copilot payloads,
│   │                               # denies writes matching policy.json; exit 2 + reason
│   ├── guard/policy.json           # protected globs, e.g. "days/*/solution.*", "src/**"
│   └── context/turn-reminder.sh    # prints current hint level / tutor reminder for per-turn hooks
├── .claude/
│   ├── skills -> ../.agents/skills # symlink (Claude doesn't scan .agents)
│   ├── settings.json               # permissions.deny Edit(...) + hooks PreToolUse/UserPromptSubmit → tutor/*,
│   │                               # optional sandbox.filesystem.denyWrite, "outputStyle": "AoC Tutor"
│   │                               # (Cursor and VS Code Copilot also read these hooks)
│   ├── output-styles/aoc-tutor.md  # based on Learning style; keep-coding-instructions: true
│   └── agents/aoc-reviewer.md      # read-only reviewer (tools: Read, Grep, Glob); Copilot CLI also loads it
├── .codex/
│   ├── hooks.json                  # PreToolUse(apply_patch|shell) → guard.py; UserPromptSubmit → reminder
│   └── config.toml                 # permission profile: "." write, solution paths read (verify project scope)
├── .gemini/settings.json           # context.fileName ["AGENTS.md"]; hooks BeforeTool(write_file|replace) → guard
├── .cursor/hooks.json              # only if Claude-hook import is off; else omit. cli.json deny Write(...)
├── .github/
│   ├── hooks/aoc-guard.json        # Copilot CLI/cloud/VS Code preToolUse → guard.py
│   ├── skills -> ../.agents/skills # only for VS Code "Copilot harness" (CLI already reads .agents)
│   └── agents/aoc-tutor.agent.md   # tools: [read, search, ...] persona
├── opencode.json                   # permissions: edit deny solution globs; agents.tutor (default_agent)
├── .opencode/agents/tutor.md       # optional markdown persona
├── mcp/ (phase 2, optional)        # aoc-tutor MCP server: get_hint, fetch_input, run_examples, render_grid
├── scripts/check-adapters.sh       # verify symlinks, run `skills-ref validate`, lint configs
└── .gitignore                      # inputs/, puzzle text, .tutor/state, *.local.*
```

### Design rules
1. **Put behavior in AGENTS.md and skills.** Adapters contain no prose beyond pointers. One file to edit.
2. **Keep SKILL.md frontmatter to spec fields only.** `disable-model-invocation: true` is acceptable (honored by Claude, Cursor, VS Code and OpenCode, ignored elsewhere) for user-only skills like `aoc-start-day`.
3. **One guard script, many trigger configs.** Write it for exit-code-2 semantics (Claude, Codex, Gemini, Cursor and Copilot all honor exit 2 or non-zero as deny). Print the reason to stderr. Accept these field names: `tool_input.file_path` (Claude), `toolArgs` (Copilot), apply_patch body paths (Codex), `write_file`/`replace` args (Gemini). Fail closed.
4. **Add a declarative deny wherever one exists** (Claude `permissions.deny`, OpenCode `permissions`, Codex profile, Cursor `cli.json`) as a second layer that works even if hooks are untrusted or disabled.
5. **Put spoiler control in the hint skill now and the MCP server later.** That is the only portable way to make "how much help" stateful.
6. **Document per-harness setup steps.** Trust the folder, approve hooks (`/hooks` in Codex), set `outputStyle`, and for Gemini copy a user policy if you want policy-engine rules.

### What is enforceable where (summary)
- **Solid** (repo config only, fully enforced): Claude Code (deny rules + hook, plus sandbox for shell), OpenCode (permissions), Codex (hooks, plus OS profile once project-scope is confirmed).
- **Enforced via hook only:** Gemini CLI (`BeforeTool`), Cursor (`preToolUse` or imported Claude hooks), Copilot CLI and cloud (`.github/hooks`). Shell writes are only heuristically covered.
- **Preview / verify:** VS Code Copilot hooks, Antigravity CLI hook and permission paths, Copilot `write()` deny (no globs).
- **Instruction only everywhere:** Socratic tone, "don't reveal the answer in chat", hint pacing. Use Claude's Learning-based output style where available and AGENTS.md and skills elsewhere.
