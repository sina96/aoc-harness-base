# Rust standards for AoC code

For **post-solve review and test help only**. Hints are about the puzzle. Read up to the `standards` level: light = Light, strict = Light + Strict. Give the reason and the level for each point, and let the learner make the change.
Sources: rustfmt style guide · Clippy docs · Rust API Guidelines (naming) · The Rust Book ch. 7, 9, 11

## Light
- **`cargo fmt` before a review.** Formatting is the tool's job, not a debate.
- **`cargo clippy --all-targets` is clean.** Each warning is a lesson: read the lint's explanation (`cargo clippy --explain <lint>`) and fix it rather than `#[allow]`ing it.
- **Names:** `snake_case` for functions, variables and modules; `UpperCamelCase` for types, traits and enum variants; `SCREAMING_SNAKE_CASE` for `const`/`static`. No `get_` prefixes.
- **Once it works**, rename one-letter bindings that live more than a few lines (`x`, `y`, `dx`, `dy`, `i` are fine for grids).
- **Shape:** one day, one file: `parse(&str) -> Model`, `part1(&str) -> u64`, `part2`, `main`. Functions take `&str`/`&[T]`, not `String`/`Vec<T>`, unless they need ownership.
- **`unwrap()` on puzzle input is fine** (The Book ch. 9: the input is known to be valid). Prefer `expect("what was expected")` where a panic would be confusing.
- **Tests:** one per part from the example, `assert_eq!`. The `#[path = "tests/…"]` module is deliberate: it stays editable in old-school mode.
- **Derive `Debug`** on your types; add `Clone, Copy, PartialEq, Eq, Hash` when they're keys or small values.

## Strict
- **Pedantic clippy:** the pack's `lint_strict` command (pedantic with an AoC allow list). Fix what's left, or justify a local `#[allow(clippy::…)]` with a comment.
- **Parse into types:** `impl FromStr for Instr { type Err = String; … }` and `line.parse::<Instr>()`. Keep `unwrap` at the top level.
- **Casts:** replace lossy `as` between integer types with `try_from`/`from`.
- **Iterators** when they read clearly; a plain `for` when they don't.
- **Shared helpers** move into `src/lib.rs` (`pub fn` with a `///` line) once two days use them.
- **Name magic numbers** (`const WIDTH: usize = 101;`).

## Skip for AoC
Result-everywhere and custom error enums, `thiserror`/`anyhow`, rustdoc on private items, `#[must_use]`, the full API Guidelines checklist, module trees per day, workspaces, `clippy::restriction`/`nursery`, `unwrap_used`, `missing_docs`, `Rc<RefCell<…>>` designs.

## Tooling
- format: `cargo fmt` (check only: `cargo fmt --check`) · lint: `cargo clippy --all-targets` · strict: the pack's `lint_strict`
- Explain a lint: `cargo clippy --explain <lint_name>` or https://rust-lang.github.io/rust-clippy/
