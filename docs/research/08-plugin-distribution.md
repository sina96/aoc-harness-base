# 08: Shipping AoC Coach as a Claude Code plugin and a Codex plugin

Snapshot from 2026-11-28. Sources: code.claude.com docs, developers.openai.com / learn.chatgpt.com docs, and the `openai/codex` source on `main` (where the Codex docs are vague). The Pi package is covered in [09-pi-package.md](09-pi-package.md); this report only lines its manifest up with the other two.

## Short answer

- **One repo works for all three harnesses.** `<owner>/aoc-harness-base` can be a normal repo, a Claude marketplace, a Codex marketplace and a Pi package at once. Each harness reads its own manifest at the root and ignores the others. There are no conflicts, provided you **do not** add a root `plugin.json` with the Agent Plugins `$schema` (see [Conflicts](#conflicts-to-avoid)).
- **Project-local is possible, but not with zero global footprint.** In both Claude and Codex, the marketplace registration and the plugin cache are always per user (`~/.claude/plugins/`, `~/.codex/plugins/`). What you *can* limit to one repo is **where the plugin is enabled**: Claude `--scope local`/`project`, and Codex `[plugins."aoc-coach@aoc-coach"]` in the project's `.codex/config.toml`. A disabled plugin loads nothing (no skills, hooks or context) in other sessions.
- **Recommended split:** the plugin or package carries the code (skills, hooks, scripts, packs, report kit). The learner's repo keeps only data in `.coach/` plus a few stable stubs written by `coach init`. Keep the copy-in installer as a second delivery mode ("vendor"), built on the same engine.

---

## Claude Code

### 1. One repo as both a project and a marketplace
Yes. A marketplace is any repo with `.claude-plugin/marketplace.json`. Plugin `source` paths resolve from the repo root, and `"./"` (the root itself) is allowed. The docs describe "a repository that is both a project and a plugin", which keeps the project's build-only submodules out of the clone ([marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference), [create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)).

```jsonc
// .claude-plugin/marketplace.json  (required: name, owner, plugins[].name, plugins[].source)
{
  "name": "aoc-coach",
  "owner": { "name": "<owner>" },
  "description": "AoC Coach: a tutor for Advent of Code",
  "plugins": [
    { "name": "aoc-coach", "source": "./", "description": "Hint ladder, guard, reviews, reports" }
  ]
}
```
```jsonc
// .claude-plugin/plugin.json  (only "name" is required; component paths must start with ./ and stay inside the plugin root)
{
  "name": "aoc-coach",
  "version": "0.2.0",
  "description": "AoC Coach for Claude Code",
  "author": { "name": "<owner>" },
  "repository": "https://github.com/<owner>/aoc-harness-base",
  "license": "MIT",
  "skills": ["./core/skills/"],
  "agents": ["./core/adapters/claude/agents/coach-reviewer.md"],
  "outputStyles": "./core/adapters/claude/output-styles/",
  "hooks": "./core/adapters/claude/hooks.json"
}
```
Rules ([manifest reference](https://code.claude.com/docs/en/plugins-reference)):
- Keep the entry name and the manifest name the same.
- `skills` adds to the default `skills/` scan. `agents` and `outputStyles` replace their default folders. `hooks` merges with `hooks/hooks.json`.
- A `CLAUDE.md` at the plugin root is **not** loaded (validate warns about it).
- Paths must not contain `..`. Symlinks that leave the plugin are rejected.

With `"source": "./"`, the whole repo (about 3.9 MB, mostly `docs/images`) is copied into the cache for each version. That's acceptable. A `git-subdir` source or a `plugin/` subfolder would trim it, but isn't needed.

Users: `claude plugin marketplace add <owner>/aoc-harness-base`, then `claude plugin install aoc-coach@aoc-coach --scope local`. Both can be done in one step with `claude plugin install aoc-coach --marketplace <owner>/aoc-harness-base --scope local` (v2.1.292+) ([install](https://code.claude.com/docs/en/plugins/install)).

### 2. Scopes: what goes where
| | Written to | Effect |
|---|---|---|
| `--scope user` | `enabledPlugins` in `~/.claude/settings.json` | on in **every** project |
| `--scope project` | `enabledPlugins` in `.claude/settings.json` (committed) | on for this repo. Each clone still has to run `claude plugin install … --scope project` once |
| `--scope local` | `enabledPlugins` in `.claude/settings.local.json` (gitignored) | on for you, in this repo only |

Always user-level, whatever the scope ([loading reference](https://code.claude.com/docs/en/plugins/loading)):
- **Marketplace registration.** `marketplace add` writes `extraKnownMarketplaces` to user settings and to `~/.claude/plugins/known_marketplaces.json`. This holds "even when you pass `--scope project`".
- **Install record and files.** `~/.claude/plugins/installed_plugins.json`, the cache at `cache/<marketplace>/<plugin>/<version>/` (`${CLAUDE_PLUGIN_ROOT}` points here), and `data/<id>/` (`${CLAUDE_PLUGIN_DATA}`).

A plugin that isn't enabled in a session loads none of its skills, hooks or agents. So local or project scope keeps AoC Coach out of unrelated sessions. The only global traces are the inert catalog and the cache.

A repo can also declare `extraKnownMarketplaces` (with optional `"autoUpdate": true`) in `.claude/settings.json`. Claude honours it only after the workspace trust dialog, then clones the marketplace ([settings reference](https://code.claude.com/docs/en/settings-reference#extraknownmarketplaces)).

**Install-free alternative:** a plugin directory with `.claude-plugin/plugin.json` placed at `<repo>/.claude/skills/aoc-coach/` loads as `aoc-coach@skills-dir`, in place, after the trust check ([create](https://code.claude.com/docs/en/plugins/create#share-the-plugin-through-a-repository)). This is project-only with no global registration, but it has no update channel. It's a good target for the copy-in mode. An installed marketplace copy with the same name takes precedence over it.

### 3. What a plugin can ship
**Can ship:**
- Skills, agents, hooks (`hooks/hooks.json` or the manifest `hooks` key), and output styles. `force-for-plugin: true` in a style's frontmatter "appl[ies] this style automatically whenever the plugin is enabled. Overrides the user's `outputStyle`" ([output styles](https://code.claude.com/docs/en/output-styles)).
- Commands (legacy), MCP and LSP servers, monitors, themes, workflows, `userConfig`, and `bin/`, which is added to the Bash tool's `PATH` while the plugin is enabled ([components](https://code.claude.com/docs/en/plugins/components)).

**Can't ship:**
- `permissions.deny`, `statusLine`, sandbox rules, or other `settings.json` keys. A plugin has no settings file.
- `CLAUDE.md` context.
- In plugin agents, `permissionMode`, `hooks`, `mcpServers` and `initialPrompt` are ignored.

So `statusLine` and the two `deny` rules stay in the learner's `.claude/settings.json`, written by `coach init`. The rules text reaches Claude through the `SessionStart` hook's `additionalContext` or an `AGENTS.md` stub.

### 4. Updates
- **Auto-update is off by default** for third-party marketplaces. To turn it on, use the toggle in `/plugin` → Marketplaces, or set `"autoUpdate": true` on the `extraKnownMarketplaces` entry in any settings file, including the learner's `.claude/settings.local.json`. It runs after the first message (random delay of up to 10 minutes). After an update, `/reload-plugins` applies it.
- **Manual update:** `claude plugin update aoc-coach@aoc-coach`, or `/plugin marketplace update aoc-coach`.
- **Versioning:** the manifest `version` wins. If it's set, users only get a new copy when you bump it. Leave it out to track commit SHAs ([host a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace)).
- **Pinning:** `marketplace add <owner>/repo#v0.2.0` (a tag or branch), or `ref`/`sha` on a `github`/`git-subdir` plugin source. Release channels need two marketplaces with different names.
- **Cleanup:** old version directories are removed 14 days after they're orphaned.

### 5. Path variables in hooks: confirmed
Hook `command`/`args` substitute `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` and `${CLAUDE_PROJECT_DIR}`, and all three are exported to the hook process. They are **not** present in the Bash tool's environment. In skill and agent Markdown, `${…}` is substituted inline when the content loads ([manifest reference: environment variables](https://code.claude.com/docs/en/plugins-reference#environment-variables)). Quote the variables in shell-form commands.

```json
{ "hooks": { "PreToolUse": [ { "matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash",
  "hooks": [ { "type": "command",
    "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/core/coach/bin/guard.py\" --harness claude" } ] } ] } }
```

---

## Codex

### 6. Plugin format, marketplaces, enablement, hooks, updates
- **Manifest discovery order** (from source: `utils/plugins/src/plugin_namespace.rs`, `exec-server-protocol/src/protocol.rs`):
  1. A root `plugin.json` *if* it declares the Agent Plugins `$schema`.
  2. Otherwise `.codex-plugin/plugin.json`, then **`.claude-plugin/plugin.json`**, then `.cursor-plugin/plugin.json`.

  Codex can therefore load a Claude-format plugin as a fallback ([build plugins](https://developers.openai.com/codex/plugins/build)).
- **`.codex-plugin/plugin.json`** ("legacy" format) takes `name`, `version`, `description`, `skills`, `mcpServers`, `apps`, `hooks` and `interface`.
- **Root Agent Plugins `plugin.json`** has skills fixed at `./skills` and MCP at `./mcp.json`. Codex extras go under `extensions["com.openai"]`.
- **Repo marketplace:** `$REPO_ROOT/.agents/plugins/marketplace.json`. Codex also reads `.claude-plugin/marketplace.json` as "legacy-compatible", and personal marketplaces live at `~/.agents/plugins/marketplace.json`. Each entry needs `name`, `source` (`{"source":"local","path":"./…"}`, or `url`/`git-subdir`/`npm`), `policy.installation`, `policy.authentication` and `category`. A local path must start with `./` and stay inside the root.
- **Install from GitHub:** `codex plugin marketplace add <owner>/aoc-harness-base` (`--ref`, `--sparse`), then install from `/plugins` in the CLI ([plugins](https://learn.chatgpt.com/docs/plugins)). The marketplace is recorded in `[marketplaces.<name>]` in `~/.codex/config.toml` ("User-level marketplace entries", per `core/config.schema.json`). The cache is `~/.codex/plugins/cache/<marketplace>/<plugin>/<version>/`.
- **Per-project enablement:** `[plugins."aoc-coach@aoc-coach"] enabled = true` in the repo's `.codex/config.toml`. This works only in trusted projects, and project config overrides user config. The browser saves user-level choices to `~/.codex/config.toml`. For project-only use, leave the user-level entry absent or set it to `enabled = false`, and enable the plugin in the project file. Verify how a plugin installed from the browser defaults before documenting this.
- **What a plugin ships:** skills, MCP servers, apps and hooks. There are no slash commands or agents. Claude `commands/` are migrated into skills at install time (`migrated-command-skills`).
- **Hooks:** the docs still say "Lifecycle hooks are supported for plugins installed manually in Codex desktop" ([build](https://developers.openai.com/codex/plugins/build)). The [hooks page](https://learn.chatgpt.com/docs/hooks) is broader: enabled plugins supply `hooks/hooks.json`, and Codex sets `PLUGIN_ROOT`/`PLUGIN_DATA` plus `CLAUDE_PLUGIN_ROOT`/`CLAUDE_PLUGIN_DATA` for compatibility. Hooks must be trusted in `/hooks`, and **"If a plugin update changes a bundled script, Codex requires a new review."** In source, the `plugin_hooks` feature flag is now `Stage::Removed` ("Removed compatibility flag for plugin-bundled lifecycle hooks"). Plugin hooks load in the shared core for any enabled plugin, **except plugins in the Agent Plugins root-manifest format, whose hooks are dropped** (`core-plugins/src/loader.rs`). **Verdict:** plugin hooks very likely run in the CLI now, but test this before relying on it. Every release that touches `guard.py` would force a re-review.
- **Updates:** `codex plugin marketplace upgrade [name]` refreshes the marketplace and re-installs configured plugins. `[marketplaces.<name>] auto_update = true` checks git plugins for updates when plugins are listed. Versions come from the `version` field; local plugins use `local`.

### 7. Agent Plugins 1.0
- **The standard:** a root `plugin.json` with `"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"` and `name`. Portable components are **only** `skills/` and `mcp.json`. Hooks, agents and commands are vendor extensions under `extensions["<reverse-domain>"]` ([VS Code reference](https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference), [Vercel changelog](https://vercel.com/changelog/introducing-agent-plugins-1-0-0)).
- **Who reads it:** Codex/ChatGPT, Cursor, GitHub Copilot, Kiro and VS Code. VS Code also reads `.claude-plugin/plugin.json`.
- **Claude Code does not read it.** It only reads `.claude-plugin/plugin.json` (code.claude.com documents no other manifest).
- **For us:** one Agent Plugins manifest would carry our skills only, and Codex would then drop the hooks. Not worth adopting now.

---

## Design

### 8. Code in the plugin, data in the repo
**The learner's repo, after `coach init`:**
```
.coach/config.toml  state.json  profile.md  concepts.md  policy.json  journal/  reports/
.coach/bin/coach.py         # 20-line launcher (stable; same path the skills already use)
.coach/.engine              # gitignored: absolute path of the current engine, rewritten every session
notes/  inputs/
AGENTS.md (short managed stub)  .gitignore block
.claude/settings.json       # statusLine + permissions.deny only (no hooks: the plugin has them)
.claude/settings.local.json # enabledPlugins {"aoc-coach@aoc-coach": true} (+ marketplace autoUpdate)
.codex/config.toml          # developer_instructions + [plugins."aoc-coach@aoc-coach"] enabled = true
.codex/hooks.json           # Codex hooks calling the launcher (stable command, so no re-review on updates)
.pi/settings.json           # pi install -l (see 09)
```
**The plugin (this repo):** `core/` (skills, coach engine, report kit, adapters) and `packs/`.

**Changes to the scripts:**
1. **`coachlib.py`: split *engine* from *project*.**
   - `ENGINE = Path(__file__).resolve().parent` is used for `core/reports`, the `docs` and `packs/`.
   - `ROOT = find_project()` is resolved in this order:
     1. `$AOC_COACH_PROJECT`
     2. `$CLAUDE_PROJECT_DIR`
     3. the `cwd` field of the hook's stdin JSON (Codex and Claude both send it)
     4. walk up from `os.getcwd()` to the first directory that has `.coach/config.toml`
     5. `git rev-parse --show-toplevel`, if it has `.coach/`
   - If none is found, return `None`. Every hook entry point then **exits 0 silently**, so even a plugin enabled by mistake at user scope is inert outside AoC repos (its skill descriptions would still load, so keep scope local).
   - `COACH = ROOT/".coach"` holds data only.
2. **`PACK`:** use `.coach/pack/` if it exists (vendor mode, or a learner override). Otherwise use `ENGINE/../../packs/<config.coach.language>`. Do the same for the reports kit: use `.coach/lib/reports` if present, otherwise `ENGINE/core/reports`.
3. **Launcher `.coach/bin/coach.py`:**
   - It finds the engine via `$CLAUDE_PLUGIN_ROOT`/`$PLUGIN_ROOT` (set in hooks), then `.coach/.engine`, then a clear error ("run `coach init` / update the plugin"). It then `exec`s `engine/core/coach/bin/coach.py` with the same arguments, plus `guard.py` and `fetch.py` siblings.
   - The `SessionStart` hook rewrites `.coach/.engine`, because `${CLAUDE_PLUGIN_ROOT}` changes with every version.
   - This keeps all existing skill text (`python3 .coach/bin/coach.py …`) working, including from the Bash tool, which has no plugin variables.
4. **Hook commands:**
   - Claude plugin `hooks.json`: `python3 "${CLAUDE_PLUGIN_ROOT}/core/coach/bin/coach.py" …`.
   - Codex: either the plugin's `hooks/hooks.json` with `"$PLUGIN_ROOT"`, or (recommended for now) project `.codex/hooks.json` calling the launcher, which avoids a re-review on each update.
   - Detect `--harness` from the env (`CLAUDE_PLUGIN_ROOT` without `PLUGIN_ROOT` means Claude) or keep the flag.
5. **`AGENTS.md` / rules:** have `session-start` print the full rules (from `core/AGENTS.md`) as context, and shrink the managed `AGENTS.md` block to a pointer. Rules then update with the plugin. Agents without hooks still get the stub plus the skills.
6. **`coach.py init`** (new; the data half of `install.py`):
   - creates `config.toml`, `state.json`, `policy.json`, `concepts.md` and the `.gitignore` block, plus the stubs above;
   - optionally runs `claude plugin install aoc-coach --marketplace <owner>/aoc-harness-base --scope local`;
   - scaffolds day files from the pack.

   `install.py` keeps doing all of this for vendor mode.
7. **Version check:** `doctor` compares the engine version with `.coach/manifest.json` and warns on a schema mismatch. `state.json` already has `"version": 1`; migrate it in place.
8. **`policy.json`:** `.coach/bin/**` stays protected. The engine lives outside the repo, which is out of reach of `Edit` anyway.

### 9. Same repo: the manifests side by side
```
aoc-harness-base/
├── .claude-plugin/marketplace.json   # Claude marketplace: plugin "aoc-coach", source "./"
├── .claude-plugin/plugin.json        # Claude manifest (paths into core/)
├── .agents/plugins/marketplace.json  # Codex marketplace: local source "./"
├── .codex-plugin/plugin.json         # Codex manifest: skills ./core/skills/, hooks optional
├── package.json                      # Pi: "pi": {extensions, skills, prompts}; no lifecycle scripts
├── core/  packs/  install.py  docs/
```
#### Conflicts to avoid
- **No root `plugin.json` with the Agent Plugins `$schema`.** Codex and VS Code would pick it over `.codex-plugin`/`.claude-plugin`, Codex would then ignore our hooks, and skills would have to sit at `./skills`.
- **Codex sees two marketplace files** (`.agents/plugins/` and the legacy `.claude-plugin/`). Give both the same `name` (`aoc-coach`) so either resolves to the same id. Check which one `codex plugin marketplace add` picks.
- **Codex falls back to `.claude-plugin/plugin.json`** only when `.codex-plugin/plugin.json` is missing. Keep the Codex manifest, so Codex doesn't load Claude's hooks file with Claude matchers.
- **Root `package.json`:** Pi runs the package manager on a clone. Claude installs npm deps only if a lockfile exists, so ship no lockfile and no scripts.
- **Duplicate skills:** if a repo has vendored `.agents/skills/coach-*` *and* the plugin is enabled, both copies load (Claude namespaces plugin skills as `aoc-coach:coach-hint`, so they don't collide but they duplicate). `coach init` in plugin mode must not copy skills. `doctor` should flag both being present.
- **Skill names:** plugin skills appear as `/aoc-coach:coach-hint`. Consider renaming the folders to `hint`, `day`, … to get `/aoc-coach:hint`. In Pi and vendor mode they would then be `/hint`; check for clashes.

A separate repo is only worth it if you want a slimmer cache (no `docs/images`) or a release cadence that differs from the installer's. A `plugin/` subfolder with `"source": "./plugin"` in the same repo gives the same result.

### 10. Keep the copy-in installer?
Yes, as `install.py --mode vendor`, next to `--mode plugin` (which is `coach init` plus the harness install commands).

| | Plugin / package | Vendor (copy-in) |
|---|---|---|
| Updates | `claude plugin update`, auto-update, `codex plugin marketplace upgrade`, `pi update` | re-run `install.py` |
| Global footprint | marketplace entry + cache under `~/.claude`, `~/.codex` (Pi `-l`: none) | none (beyond trust records) |
| Works offline / pinned forever | pinned via tag; needs network once | yes; everything is in the repo |
| Other agents (Cursor, Copilot, any `AGENTS.md` reader) | Codex/Cursor/VS Code could read it; others no | yes (`.agents/skills`, `AGENTS.md`) |
| Repo noise | a few stubs | ~40 managed files |
| Hard enforcement extras (deny, statusLine) | still need the `coach init` stubs | included |

**Which to recommend:**
- **Plugin mode** for learners on Claude Code, Codex or Pi who want updates. Use local scope, and for Pi `pi install -l`.
- **Vendor mode** for other agents, offline use, a frozen setup for a course or a workshop, or anyone who wants zero user-level state. Vendor mode can also install into `.claude/skills/aoc-coach/` as a skills-dir plugin, so it shares one Claude layout with plugin mode.
