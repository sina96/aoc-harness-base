# Pi 1.7.0 — self-report (asked directly in Pi, 2026-11-28)

Package: `@earendil-works/pi-coding-agent` 1.7.0. Paths relative to the installed package.

## Key facts
- **Context**: one file per dir, order `AGENTS.override.md` → `AGENTS.md` → `AGENTS.MD` → `CLAUDE.md` → `CLAUDE.MD`. Agent dir (`~/.pi/agent`) first, then root→cwd. Loads even without project trust (`--no-context-files` disables). (`docs/configuration.md`, `dist/core/resource-loader.js:129–208`)
- **Skills**: Agent Skills spec. Scans `.agents/skills/` (cwd + ancestors up to git root), `<cwd>/.pi/skills/`, user `~/.agents/skills/`, `~/.pi/agent/skills/`. Recursive. Metadata advertised; `/skill:<name>` loads explicitly. Project discovery is trust-gated. (`docs/skills.md`)
- **Prompt templates**: `.pi/prompts/<name>.md` → `/<name>`; frontmatter `description`, `argument-hint`; `${1:-default}` args; `/reload`. (`docs/prompt-templates.md`)
- **Extensions**: `.pi/extensions/*.ts` auto-discovered (TS loaded directly, no build), trust-gated (`/trust`, `--approve`). API used:
  - `pi.on("session_start")`, `pi.on("before_agent_start")` → `event.systemPromptOptions.sections.<key> = text`
  - `pi.on("tool_call")` → `return { block: true, reason }` for `edit`/`write`
  - `pi.registerCommand(name, { description, handler })`, `pi.sendUserMessage(text, { deliverAs: "followUp" })`
  - `ctx.ui.setStatus(key, text)` (footer/status)
  - `pi.exec(process.execPath, [script, json], { cwd, signal, timeout })` — no shell; use for shared guard script
  - Static alternative to injection: `.pi/APPEND_SYSTEM.md`
- **Bash writes NOT caught** by `tool_call` path checks (bash arrives as a command string). Guard is a tutoring guard, not a security boundary. `user_bash` hook exists for user `!` commands.
- **Isolation**: nothing global needed. `--agent-dir .coach/pi-agent` isolates settings/auth/sessions; `--no-skills --skill <path>` limits skills. Can pin Pi as a project devDependency.

Reference examples in the package: `examples/extensions/protected-paths.ts`, `examples/extensions/status-line.ts`.
