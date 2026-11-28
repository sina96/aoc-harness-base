# 07: Language standards for Rust and Kotlin (plus TS/Python)

Research date: 2026-11-28. Scope: how AoC Coach can help learners follow each language's conventions and tooling (structure, naming, error handling, tests, idioms, lint/format) in puzzle code. Go is covered in a separate report.

## TL;DR

- **Add one file per pack: `packs/<lang>/standards.md`** (30–50 lines). Split it into a **light** section, a **strict** section and a **skip for AoC** section. Add a `standards` toggle (`off` / `light` / `strict`, default `light`). Let the learner override or extend it with `.coach/standards.md`.
- The coach applies standards **only after a part is solved** (in `coach-review`) and in **scaffolding** (the templates already follow them). It **never** applies them during hints. A failed lint is something to teach, not a gate.
- **Tooling does most of the work cheaply.** Rust: `cargo fmt` + `cargo clippy` (already wired); add an opt-in pedantic command for `strict`. Kotlin: the pack has **no formatter** today (`format = ""`). Wire **ktlint**, either as the standalone CLI or through the `org.jlleitschuh.gradle.ktlint` plugin. Skip detekt for now (Kotlin-version friction, low value for puzzle code).
- **Don't vendor an external skill set.** The existing Rust/Kotlin agent skills target production code: thiserror/anyhow, async, API design, KMP, coroutines. They would push AoC code toward overkill and cost context. Instead, allow an optional pointer (`standards_source`) for learners who already installed one.

---

## 1. What exists in the packs today

- `packs/rust/pack.toml`: `lint = "cargo clippy --all-targets"`, `format = "cargo fmt"`. Edition 2024. Days are `src/bin/yYYYYdDD.rs`, which is the standard Cargo multi-binary layout. Tests are pulled in with `#[path = "tests/…"] mod tests;`. That is deliberately non-standard so tests stay editable in old-school mode, and the standards file should say so, so the coach doesn't "fix" it.
- `packs/kotlin/pack.toml`: `lint = "./gradlew build"` (compile + tests, no style checking), `format = ""`. Days are `src/main/kotlin/y2026/Day07.kt` in package `y2026`, which matches the Kotlin package-to-directory rule. `Input.kt` is in the default (root) package, a small, acceptable deviation for a tiny project.
- `idioms.md` / `footguns.md` / `primer.md` already cover a lot of "idiomatic code". **`standards.md` should not repeat them.** It should cover conventions (naming, layout, error style, test style) and tooling.
- `coach-review` has `review_depth` quick/thorough, and quick review draws bullets from idioms/footguns. There is a `language_tips` toggle (occasional/off/always) for in-flight remarks. Standards plug into both.
- Python already uses `uvx ruff check .` / `uvx ruff format .`. TypeScript has `lint = "bunx tsc --noEmit"` and `format = ""`.

## 2. Authoritative sources

### Rust
| Source | What it gives | AoC relevance |
|---|---|---|
| Rust Style Guide (rustfmt's spec): https://doc.rust-lang.org/nightly/style-guide/ | 4-space indent, 100-col max width, formatting of items/exprs | **High, but free**: `cargo fmt` enforces it, so the learner never memorizes it |
| Clippy lint groups: https://doc.rust-lang.org/clippy/lints.html | `correctness` (deny), `suspicious`/`complexity`/`perf`/`style` (warn) are on by default; `pedantic`, `restriction`, `nursery`, `cargo` are allow-by-default. Clippy's docs say to cherry-pick `pedantic` and **not** to enable `restriction`/`nursery` wholesale | **High.** Default clippy is the single best "idiomatic Rust" teacher for a beginner. Pedantic suits a strict mode, with a few noisy lints allowed |
| Cargo `[lints]` table (stable since 1.74): https://doc.rust-lang.org/cargo/reference/manifest.html#the-lints-section | Configure lint levels in `Cargo.toml` instead of attributes. Groups need `priority = -1` | Medium: lets strict mode live in config, not in every file |
| Rust API Guidelines: https://rust-lang.github.io/api-guidelines/ | Naming (C-CASE: `snake_case` fns/vars/modules, `UpperCamelCase` types, `SCREAMING_SNAKE_CASE` consts; C-CONV `as_`/`to_`/`into_`), common trait derives (C-COMMON-TRAITS), docs, `FromStr` | **Low/partial.** Naming and conversions apply. Docs, crate metadata, future-proofing, `Send/Sync` don't: AoC code has no public API |
| The Book ch. 7, packages/crates/modules: https://doc.rust-lang.org/book/ch07-00-managing-growing-projects-with-packages-crates-and-modules.html; Cargo package layout: https://doc.rust-lang.org/cargo/guide/project-layout.html | `src/lib.rs` + `src/bin/*.rs`, `mod` files, `pub` visibility | Medium: the pack layout already follows this. Teach "shared helpers go in `lib.rs`, a day stays one file" |
| The Book ch. 11, tests: https://doc.rust-lang.org/book/ch11-01-writing-tests.html | `#[cfg(test)] mod tests`, `assert_eq!`, `#[should_panic]`, `#[ignore]` | High: test style for the day test |
| The Book ch. 9, errors: https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html | "unwrap/expect are fine in examples, prototypes and tests", and when the input is known to be valid | **Key for AoC:** it justifies `unwrap`/`expect` on puzzle input and is the authoritative counter to "Result everywhere" |
| Apollo's Rust Best Practices handbook: https://github.com/apollographql/rust-best-practices (Apache-2.0, ~170★) | Readable chapters on clippy discipline, errors, tests | Good secondary reading. Production-oriented (thiserror/anyhow, no unwrap in prod) |

### Kotlin
| Source | What it gives | AoC relevance |
|---|---|---|
| Kotlin coding conventions: https://kotlinlang.org/docs/coding-conventions.html | Directory follows the package with the common root omitted. A file with one class is named after it; otherwise give it a descriptive UpperCamelCase name, avoid `Util`. A file may hold related declarations "not exceeding a few hundred lines". Class layout (properties → secondary constructors → methods → companion). Naming (lowerCamelCase fns/props, UpperCamelCase types, `SCREAMING_SNAKE` for `const val` and deeply immutable top-level vals). 4 spaces. Prefer expression bodies; string templates over concatenation; `$x` without braces | **High.** Naming, expression bodies, templates, file naming and package/dir mapping all apply directly |
| Kotlin idioms: https://kotlinlang.org/docs/idioms.html | `?:`, `when`, scope functions, `require`/`check`/`error` | High (partly already in `idioms.md`) |
| Android Kotlin style guide: https://developer.android.com/kotlin/style-guide | Stricter Google variant: 100-col, no wildcard imports, ordering, KDoc rules | Low: more Android/Google-specific. ktlint's `android_studio` style models it. Use the official style instead |
| ktlint: https://pinterest.github.io/ktlint/ (latest 1.8.0); Gradle plugin `org.jlleitschuh.gradle.ktlint`: https://github.com/JLLeitschuh/ktlint-gradle (latest v14.2.0) | Linter **and formatter**. `ktlint_official` code style is the default (also `intellij_idea`, `android_studio`). Configured via `.editorconfig`. Plugin tasks `ktlintCheck` / `ktlintFormat`. **The plugin wires `ktlintCheck` into `check`**, so `./gradlew build` starts failing on style | **High value, low cost.** This is Kotlin's `gofmt`/`cargo fmt` |
| detekt: https://detekt.dev (stable 1.23.8 from Feb 2025; 2.0 still alpha) | Static analysis: complexity, naming, potential bugs | **Low for now.** 1.x is built against Kotlin 2.0.x and the pack uses Kotlin 2.4, so expect version friction. Its complexity rules (LongMethod, MagicNumber, ComplexCondition) mostly nag puzzle code. Revisit when 2.0 is stable |
| `kotlin.code.style=official` in `gradle.properties` | Makes IntelliJ use the official style | Cheap. Already there or trivial to add to the repo template |

### TypeScript and Python (brief)
- **Python:** PEP 8 https://peps.python.org/pep-0008/ (naming, imports, layout) and PEP 257 docstrings. **Ruff** https://docs.astral.sh/ruff/ formats and lints, and replaces black/flake8/isort. The pack already wires `ruff check` / `ruff format`. Light mode can use ruff's default rules (`E4,E7,E9,F`). Strict mode can add `I` (isort), `UP` (pyupgrade), `B` (bugbear), `SIM`, `N` (pep8-naming) and `PERF`. Type hints are recommended; `mypy`/`pyright` only in strict.
- **TypeScript:** typescript-eslint https://typescript-eslint.io/ (`recommended`, `strict`, `stylistic` configs) or **Biome** https://biomejs.dev/ (one fast binary that formats and lints, no config needed). For a Bun-based AoC repo, **Biome** is the cheap choice: `bunx @biomejs/biome check --write .`. Fill the empty `format` with `bunx @biomejs/biome format --write .`. Keep `tsc --noEmit` with `"strict": true` as the type gate.

## 3. Existing agent skills and rules repos

Metadata from the GitHub API, 2026-11-28.

| Repo | Contents | Size / activity | License | Fit for AoC Coach |
|---|---|---|---|---|
| **spf13/go-skills**: https://github.com/spf13/go-skills (the user's reference) | 7 skills. The `go` skill is one `SKILL.md` with "when to activate / not", version gating and core principles, plus `references/*.md` (testing, stdlib, concurrency, …) loaded on demand. Installed as a Claude Code plugin marketplace or via `~/.agents/skills` | 721★, ~470 KB, active | MIT | A **format** model worth copying (short index + references on demand), not content for us |
| **leonardomso/rust-skills**: https://github.com/leonardomso/rust-skills | 268 rules in 26 categories (API design 23, memory 20, async 20, testing 17, naming 16, project structure 15, linting 12, errors 11, …). `SKILL.md` is a one-line-per-rule index; each rule is its own file with bad/good examples. `npx skills add leonardomso/rust-skills` | 767★, ~500 KB, pushed 2026-11-26 | MIT | Best Rust rules set found and well structured. **Overkill for AoC**: most categories (async, unsafe, serde, observability, API design) never apply, and its error rules push thiserror/anyhow. Suitable as an **optional external pointer** for strict mode, or as a source to cite rules from (MIT) |
| **apollographql/rust-best-practices**: https://github.com/apollographql/rust-best-practices | Handbook in 9 chapters. Has an `AGENTS.md` and `.codex/`, so it's usable as agent context | 171★, ~550 KB | Apache-2.0 | Good human reading for "why". Production stance on unwrap |
| **Jeffallan/claude-skills**: https://github.com/Jeffallan/claude-skills (`plugin/skills/rust-engineer`, `plugin/skills/kotlin-specialist`) | Large catalog of persona-style skills. Rust: ownership/async/errors/traits/testing references. Kotlin: coroutines/Flow, Compose, Ktor, KMP, DSL idioms | 12.5k★, ~14 MB (whole catalog), active | MIT | Popular but app/production-oriented (coroutines, KMP, Ktor). **Poor fit** for puzzle code |
| **Kotlin/kotlin-agent-skills** (official JetBrains): https://github.com/Kotlin/kotlin-agent-skills | 10 skills, all **tooling/migration** (AGP 9, Gradle toolchain, Java→Kotlin, JPA mapping, immutable-collections migration, native build performance). **No coding-conventions skill** | 1.1k★, ~380 KB, active | Apache-2.0 | Not relevant now. Watch it: an official "kotlin conventions" skill would be the natural pointer if one appears |
| **PatrickJS/awesome-cursorrules**: https://github.com/PatrickJS/awesome-cursorrules | Cursor `.mdc` rule files. Rust entries are `rust.mdc` (actually Solana/Anchor) and `rust-general.mdc`. Kotlin entries are Ktor, Spring Boot and Compose | 41k★ | CC0-1.0 | Low quality and domain-specific. Not useful |
| Smaller Rust skills found in skill directories (e.g. skills.sh, claudeskills.info): neoeinstein/claude-plugins `rust-best-practices`, pedronauck `rust-best-practices`, sammcj `rust`, kentoshimizu `rust-style-guide` | Mostly short guideline lists or re-packaged Apollo/API-guidelines content | Few stars | Mixed or unstated | Not worth depending on |

**Takeaway:** nothing on the market is an "AoC-appropriate standards" skill. The useful ideas to borrow are go-skills' **"when NOT to use"** section and **reference files loaded on demand**, and rust-skills' **one-line index of rules with stable IDs**. For Kotlin, the official conventions page plus ktlint already *is* the standard. No skill adds much.

## 4. Fit for AoC: what matters and what's overkill

**Worth teaching (cheap, transferable):**
- **Formatting, entirely by tool.** `cargo fmt`, `ktlint -F`, `ruff format`, `biome format`. Zero discussion; the coach just suggests running it.
- **Naming.** Case conventions; descriptive names over `a`, `b`, `tmp` once the solution works; Rust conversion prefixes; Kotlin `SCREAMING_SNAKE` only for true constants.
- **Default lints.** Default clippy is effectively a free idiom tutor (`needless_range_loop`, `manual_*`, `redundant_clone`, `len_zero`, …). Each warning is a 1-bullet review item.
- **Shape of a day file.** `parse` → `part1` → `part2`, small pure functions taking `&str`/`String` and returning a number, no globals or mutable statics, shared helpers in `lib.rs`/`Input.kt` only once they're used in two or more days.
- **Test style.** One example test per part, named `part1_example`; `assert_eq!(want, got)` / `assertEquals(expected, actual)`; tests read like a spec.
- **Error handling sized to the problem.** Trusted input means `unwrap`/`expect("why")` in Rust and `error("bad line: $line")` / `requireNotNull` in Kotlin. Rust's Book explicitly endorses this. A good teachable upgrade is `impl FromStr for Instr` (Rust) or a `parse` companion function (Kotlin), because it's idiomatic *and* useful in AoC.

**Overkill for puzzle code (the coach should explicitly not push these):**
- Rust API Guidelines beyond naming and conversions: rustdoc on everything, `#[must_use]`, `Send`/`Sync`, sealed traits, crate metadata, semver.
- Result-everywhere error types; `thiserror`/`anyhow` (they're also third-party deps, which SPEC rule 6 forbids).
- Deep module trees, a `mod.rs` per concept, a `utils` grab-bag, workspaces.
- `clippy::restriction` or `nursery` wholesale; `unwrap_used`/`expect_used`; `missing_docs`.
- Kotlin: one top-level class per file for tiny helper types (the conventions *allow* related declarations together); KDoc on everything; detekt complexity thresholds (`MagicNumber`, `LongMethod`) on puzzle logic; coroutines; Android style guide specifics.
- Performance micro-idioms before correctness.

**Pedantic clippy on AoC code.** It's worth it in strict mode but noisy. The usual offenders are `cast_possible_truncation`, `cast_sign_loss`, `cast_possible_wrap`, `cast_precision_loss` (grid `usize`↔`i64` casts everywhere), `similar_names`, `many_single_char_names` (`x`, `y`, `dx`, `dy`), `missing_panics_doc` and `must_use_candidate` (mostly on `pub` helpers in `lib.rs`). Allow these in strict mode. The cast lints are arguably teachable: they make the learner reach for `try_from`, which `footguns.md` already recommends. So a "strict+casts" variant is possible, but default to allowing them.

**Should the packs wire lint/format?** Yes. They already have the keys, and running them is the most context-efficient way to "apply standards", because the tool does the checking and the coach only explains. Concretely:
- Rust: keep `lint = "cargo clippy --all-targets"` and `format = "cargo fmt"`. Add `lint_strict = "cargo clippy --all-targets -- -W clippy::pedantic -A clippy::cast_possible_truncation -A clippy::cast_sign_loss -A clippy::cast_possible_wrap -A clippy::cast_precision_loss -A clippy::similar_names -A clippy::many_single_char_names -A clippy::missing_panics_doc -A clippy::must_use_candidate"`. Alternatively, put the same config in a `[lints.clippy]` table only when the learner opts into strict, since `Cargo.toml` edits are scaffold-time. The command-line form is simpler and leaves the repo untouched.
- Kotlin: there are two options.
  1. **Standalone ktlint CLI** (`brew install ktlint`): `lint = "ktlint 'src/**/*.kt'"`, `format = "ktlint -F 'src/**/*.kt'"`. No build changes and no effect on `./gradlew build`. Doctor would add an optional check for `ktlint --version`.
  2. **Gradle plugin** in the repo template: `id("org.jlleitschuh.gradle.ktlint") version "14.2.0"`, then `lint = "./gradlew ktlintCheck"` and `format = "./gradlew ktlintFormat"`. Self-contained (no extra install, matches the "Gradle does everything" story). **But** it hooks `ktlintCheck` into `check`/`build`. Either keep `lint` pointed at `ktlintCheck` and stop calling `./gradlew build` a lint, or set `ktlint { ignoreFailures.set(true) }` so style never breaks a build mid-puzzle.

  **Recommendation: option 2 with `ignoreFailures = true`.** One toolchain, no brew step, and learners see the real-world setup. Add `.editorconfig` with `ktlint_code_style = ktlint_official`. Optionally also `kotlin.code.style=official` in `gradle.properties`. The compiler's own warnings (unused variables, etc.) still come from `./gradlew build`, so keep that as `build`/`check`, not as "lint".
- TS: `format = "bunx @biomejs/biome format --write ."`; `lint_strict = "bunx @biomejs/biome lint ."`.
- Python: no change. `lint_strict = "uvx ruff check --select E,F,I,UP,B,SIM,N,PERF ."`.

Run lint/format only when the learner agrees, or when the coach itself is reviewing. Never auto-run `format` on their file without asking: in old-school mode the agent can't edit puzzle source anyway, so the learner runs it.

## 5. Proposed design (works across packs)

### 5.1 Where standards live
```
packs/<lang>/standards.md        # shipped, 30–50 lines, three sections + tooling
.coach/pack/standards.md         # installed copy (as with the other pack files)
.coach/standards.md              # OPTIONAL learner file: additions/overrides, wins on conflict
~/.config/aoc-coach/standards/<lang>.md   # OPTIONAL, used when global_profile = true
```
Fixed section headings let the coach read only what the level needs:
```
## Light    (always applied when standards ≠ off)
## Strict   (added at strict)
## Skip for AoC  (things the coach must not push, at any level)
## Tooling  (commands; mirrors pack.toml)
```
Keep `idioms.md` for *techniques* and `standards.md` for *conventions + tooling*. Each standards bullet gets a short stable id (`R-NAME-1`, `K-ERR-2`) so reviews and the concept log can refer to them, borrowing rust-skills' indexing.

### 5.2 Levels (new toggle `standards`)
| Level | Review behaviour | Commands the coach may suggest |
|---|---|---|
| `off` | Ignore `standards.md`. Reviews are about idioms/complexity only | none |
| `light` (default) | **Quick review:** at most 1 of the 3 bullets may be a standards item, picked from the **Light** section or a default-lint warning. **Thorough review:** a short "Conventions" subsection | `format`, `lint` |
| `strict` | Light + **Strict** section. Thorough review always runs `lint_strict` (with consent) and groups findings: fix now / worth knowing / ignore for AoC | `format`, `lint`, `lint_strict` |

Add the row to the `coach-settings` table: `| standards | off / light / strict | conventions and lint level used in reviews |`. Change it with `::set standards strict`.

### 5.3 Customizability
- **Own file:** `.coach/standards.md`, free-form, optionally with the same headings. The review skill reads it after the pack file; on conflict the learner's file wins. Example uses: "I'm preparing for a job that uses anyhow; nudge me toward Result in parse()", or "prefer `for` loops over long iterator chains for readability".
- **External skill set:** an optional `standards_source` setting (path or installed skill name, e.g. `.claude/skills/rust-skills`). Only at `strict`, the review consults it **for the specific findings in hand** (open the 1–3 rule files matching the lint or issue, never the whole set), and filters its advice through **Skip for AoC**. The coach never installs it; the learner does (`npx skills add leonardomso/rust-skills`). This handles the go-skills-style use case without vendoring 268 production rules.
- **Pack authors:** SPEC.md gains a `standards.md` entry and `lint_strict` in `[commands]` (optional, may be empty).

### 5.4 When the coach applies standards
1. **Never during hints or before a part is solved.** Standards compete with the puzzle for attention. `coach-hint` doesn't read `standards.md`. The only exception is the existing `language_tips` toggle: at `always`, a single in-flight remark may come from **Light**, and only if it isn't puzzle logic. A compile error a lint would explain doesn't count; that's debugging, so help.
2. **Post-solve review (main channel).** `coach-review` step 1 adds: "If `standards` ≠ off, read `.coach/pack/standards.md` (+ `.coach/standards.md`). If the learner agrees, run `lint` (or `lint_strict` at strict) and turn the warnings into teaching bullets, ranked by learning value. Never list more than three. Never recommend anything under *Skip for AoC*." The learner applies the fixes, following the existing "the learner rewrites" rule.
3. **Scaffolding.** The templates must pass `format` and `lint` (and `lint_strict` with its allows) out of the box. Add this to the SPEC checklist: `<format>`, then `<lint>`, both clean on the fresh day. A learner's first clippy/ktlint run should only ever flag *their* code.
4. **Cross-language compare** (already in `coach-review`) can also contrast conventions, e.g. Rust `FromStr` vs Kotlin companion `parse`, `Result` vs `error()`.
5. **Concept log.** Conventions can be logged as concepts too, e.g. `- FromStr parsing — learning (2026/07)`. No new mechanism needed.

### 5.5 Draft `packs/rust/standards.md`
```markdown
# Rust standards for AoC code

Sources: rustfmt style guide, Clippy, Rust API Guidelines (naming only), The Book ch. 7/9/11.
The coach raises these only after a part is solved. The learner makes the changes.

## Light
- R-FMT: Run `cargo fmt` before a review. Never argue about formatting by hand.
- R-LINT: `cargo clippy --all-targets` should be clean. Each warning is a lesson: read the
  lint's explanation link and fix it rather than `#[allow]`-ing it.
- R-NAME-1: `snake_case` for fns, vars and modules, `UpperCamelCase` for types/traits/enum
  variants, `SCREAMING_SNAKE_CASE` for `const`/`static`. Avoid `get_` prefixes.
- R-NAME-2: Once it works, rename one-letter bindings that live more than a few lines
  (`x`, `y`, `dx`, `dy`, `i` for grid work are fine).
- R-SHAPE: One day = one file: `parse(&str) -> Model`, `part1(&str) -> u64`, `part2`, `main`.
  Functions take `&str`/`&[T]`, not `String`/`Vec<T>`, unless they need ownership.
- R-ERR-1: `unwrap()` on puzzle input is fine (The Book ch. 9: valid input is known).
  Prefer `expect("what was expected")` where a panic would be confusing.
- R-TEST: One test per part from the example: `fn part1_example()` with `assert_eq!`.
  Keep the `#[path = "tests/…"]` module: it's deliberate (editable in old-school mode).
- R-DERIVE: Derive `Debug` on your types; add `Clone, Copy, PartialEq, Eq, Hash` when
  they're keys or small values.

## Strict
- R-PED: `cargo clippy --all-targets -- -W clippy::pedantic` with the AoC allow list in
  Tooling. Fix what's left or justify a local `#[allow(clippy::…)]` with a comment.
- R-ERR-2: Parse into types with `impl FromStr for Instr { type Err = String; … }`
  and `line.parse::<Instr>()`; keep `unwrap` at the top level only.
- R-CAST: Replace `as` between integer types with `try_from`/`from` where it can lose data.
- R-ITER: Prefer iterator chains when they read clearly; a plain `for` is fine when they don't.
- R-LIB: Move a helper into `src/lib.rs` (`pub fn`, with a `///` doc line) once two days use it.
- R-CONST: Name magic numbers (`const WIDTH: usize = 101;`).

## Skip for AoC
Result-everywhere and custom error enums, `thiserror`/`anyhow`, rustdoc on private items,
`#[must_use]`, the full API Guidelines checklist, module trees per day, workspaces,
`clippy::restriction`/`nursery`, `unwrap_used`, `missing_docs`, `Rc<RefCell<…>>` designs.

## Tooling
- format: `cargo fmt`   (check only: `cargo fmt --check`)
- lint:   `cargo clippy --all-targets`
- strict: `cargo clippy --all-targets -- -W clippy::pedantic -A clippy::cast_possible_truncation
  -A clippy::cast_sign_loss -A clippy::cast_possible_wrap -A clippy::cast_precision_loss
  -A clippy::similar_names -A clippy::many_single_char_names -A clippy::missing_panics_doc
  -A clippy::must_use_candidate`
- Explain a lint: `cargo clippy --explain <lint_name>` or https://rust-lang.github.io/rust-clippy/
```

### 5.6 Draft `packs/kotlin/standards.md`
```markdown
# Kotlin standards for AoC code

Sources: kotlinlang.org coding conventions + idioms, ktlint (ktlint_official style).
The coach raises these only after a part is solved. The learner makes the changes.

## Light
- K-FMT: Run `./gradlew ktlintFormat` before a review; `./gradlew ktlintCheck` should be
  clean. Style is the formatter's job, not a debate.
- K-LAYOUT: The package matches the directory: `src/main/kotlin/y2026/Day07.kt` →
  `package y2026`. One day per file; the test mirrors it under `src/test/kotlin/y2026/`.
- K-NAME-1: `lowerCamelCase` functions/properties/locals, `UpperCamelCase` classes/objects,
  `SCREAMING_SNAKE_CASE` only for `const val` and deeply immutable top-level vals.
  Two-letter acronyms are upper case (`IO`), longer ones are capitalized (`Xml`).
- K-NAME-2: Once it works, rename short-lived names that grew (`x`, `y`, `p` for points are fine).
- K-EXPR: Prefer expression bodies (`fun part1(input: String) = …`) and `when` expressions;
  string templates (`"$x,${p.y}"`) instead of `+` concatenation.
- K-VAL: `val` over `var`, read-only `List`/`Map` over mutable ones at function boundaries.
- K-ERR-1: Trusted input: fail loudly with context, `?: error("bad line: $line")`,
  `requireNotNull(m) { "…" }`; avoid `!!` (see footguns.md).
- K-TEST: kotlin.test `assertEquals(expected, actual)`; one test per part from the example.
  Backtick names (`fun \`part 1 example\`()`) are fine in tests only.

## Strict
- K-TYPES: Model input with a `data class` + a `companion object { fun parse(line: String) }`
  or a top-level `parseX` function, rather than passing `List<List<String>>` around.
- K-SEALED: Use `enum class`/`sealed interface` + exhaustive `when` for instruction sets.
- K-FILE: If a helper type grows past a few lines or is reused, give it its own file named
  after it (conventions: one class → file named like the class; avoid `Utils.kt`).
- K-SCOPE: Scope functions (`let`, `also`, `apply`) only when they make the code clearer;
  no nested `let` chains.
- K-ORDER: Class layout: properties, init, secondary constructors, functions, companion last.
- K-WARN: `./gradlew build` with zero compiler warnings (unused vars/params, deprecated APIs).

## Skip for AoC
KDoc on everything, detekt complexity thresholds (MagicNumber, LongMethod) on puzzle logic,
one-class-per-file for tiny private helpers, coroutines/Flow, DI, Android style-guide
specifics, Result/Either wrappers for trusted input, interfaces with a single implementation.

## Tooling
- format: `./gradlew ktlintFormat`
- lint:   `./gradlew ktlintCheck`   (style)   +   `./gradlew build`   (compile warnings, tests)
- Setup (repo template): `plugins { id("org.jlleitschuh.gradle.ktlint") version "14.2.0" }`,
  `ktlint { ignoreFailures.set(true) }` so style never breaks a mid-puzzle build;
  `.editorconfig`: `[*.{kt,kts}]` / `ktlint_code_style = ktlint_official`.
- No-Gradle alternative: `brew install ktlint`; `ktlint "src/**/*.kt"`, `ktlint -F "src/**/*.kt"`.
```

### 5.7 Changes needed (for whoever implements; not done in this research task)
1. `packs/SPEC.md`: document `standards.md` (fixed headings) and optional `[commands] lint_strict`. Add "fresh day passes `format` + `lint`" to the checklist.
2. `packs/{rust,kotlin,python,typescript,go}/standards.md` (Go from the other report).
3. `packs/kotlin`: add the ktlint plugin + `.editorconfig` to the repo template, then set `lint`/`format`. Verify the templates pass `ktlintCheck`. In particular, `Input.kt` in the default package and `object DayNN` + top-level `main` should satisfy ktlint's `filename` rule, since a file with more than one top-level declaration just needs a PascalCase name. Run it to confirm.
4. `packs/typescript/pack.toml`: `format = "bunx @biomejs/biome format --write ."`.
5. `core/coach/bin/coachlib.py`: add the `standards` toggle (default `light`) and optional `standards_source`. Add the row to `coach-settings`.
6. `core/skills/coach-review/SKILL.md`: one paragraph as in §5.4.2. `coach-hint`: one line, "don't apply standards.md".

## 6. Recommendation

1. **Do it, and keep it small:** one `standards.md` per pack with Light / Strict / Skip-for-AoC / Tooling sections, plus a `standards` toggle defaulting to **light**. Apply standards only in post-solve review and scaffolding, never in hints.
2. **Lean on tools, not prose.** Rust is already wired (`cargo fmt`, `cargo clippy`). Add a pedantic `lint_strict` with an AoC allow list. **Kotlin's biggest gap is the missing formatter: add ktlint via the Gradle plugin with `ignoreFailures = true`.** Skip detekt until 2.0 is stable.
3. **The "Skip for AoC" list matters most.** Generic Rust/Kotlin skills will otherwise push production habits (Result-everywhere, thiserror/anyhow, docs, module trees, coroutines) that make puzzle code worse and distract a beginner.
4. **Don't vendor external skills.** Support `.coach/standards.md` for personal rules and an optional `standards_source` pointer (e.g. leonardomso/rust-skills, MIT, the best-structured Rust set) consulted per finding in strict mode only. For Kotlin, no conventions skill is worth pointing at yet. The official conventions page plus ktlint is the standard; watch Kotlin/kotlin-agent-skills in case JetBrains adds one.
5. For a learner new to Rust, the highest-return habit is **"run clippy after each solve and fix one warning"**. For Kotlin, it's **"run ktlintFormat, then make it more expression-oriented"** (expression bodies, `when`, `val`, templates).
