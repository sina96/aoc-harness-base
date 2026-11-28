# 09: Shipping AoC Coach as a Pi package (Pi 1.7 self-report)

Asked directly in Pi 1.7.0, November 2026. Paths are relative to the installed `@earendil-works/pi-coding-agent` package.

## Findings

1. **The repo root can be the package root.** A root `package.json` with a `pi` manifest selects what Pi loads. The rest of the repo (installer, other adapters) is ignored by Pi but still cloned, because Pi runs a plain `git clone`.
   ```json
   { "name": "aoc-coach", "version": "0.1.0", "private": true,
     "pi": { "extensions": ["core/adapters/pi/.pi/extensions/coach.ts"],
             "skills": ["core/skills"],
             "prompts": ["core/adapters/pi/.pi/prompts"] } }
   ```
   Globs skip any dot-prefixed path segment, so `.pi/prompts/*.md` matches nothing; list the directory itself. (`docs/packages.md`, `dist/core/package-manager.js`)
2. **Project-only install:** `pi install -l 'git:github.com/OWNER/aoc-harness-base@v0.1.0'` writes to the project's `.pi/settings.json` and clones **into the project** at `.pi/git/github.com/OWNER/aoc-harness-base` (gitignore it).
   - `pi update --extensions` updates packages. Without a ref, Pi follows the clone's upstream. With `@v0.1.0`, Pi stays on that ref.
   - To move a pin, edit `.pi/settings.json`, then run `pi update <source>`.
3. **Package files:** resolve them from `import.meta.url` (e.g. `new URL("../../../../../", import.meta.url)` from `core/adapters/pi/.pi/extensions/coach.ts`). Use `ctx.cwd` for the learner's project, and run `pi.exec("python3", [script], { cwd: ctx.cwd })`.
4. **Data files** (Markdown, templates, JSON) can ship in the package and be read at runtime. The checkout is read-only in practice: updates run `git reset --hard` and `git clean -fdx`. Learner state belongs in the project's `.coach/`.
5. **Duplicate skills:** a name collision loads one copy and reports a diagnostic. The project's `.agents/skills` copy wins over the package's. To avoid two copies, either skip copying skills or install with `{"source": "...", "skills": []}`.
6. **Gotchas:**
   - Installs and loads are trust-gated (`--approve` covers one command).
   - A root `package.json` makes Pi run the JS package manager on a fresh clone, so keep it free of lifecycle scripts.
   - `.ts` extensions load through Jiti, so no build step is needed.
   - On Windows, use Git for Windows or WSL, and make the Python command configurable (`py -3`).
