# Kotlin standards for AoC code

For **post-solve review and test help only**. Hints are about the puzzle. Read up to the `standards` level: light = Light, strict = Light + Strict. Give the reason and the level for each point, and let the learner make the change.
Sources: kotlinlang.org/docs/coding-conventions.html · kotlinlang.org/docs/idioms.html · ktlint (ktlint_official style)

## Light
- **Formatter first:** `./gradlew ktlintFormat` before a review; `./gradlew ktlintCheck` should be clean. Style is the formatter's job, not a debate.
- **Packages match directories:** `src/main/kotlin/y2026/Day07.kt` → `package y2026`. One day per file; the test mirrors it under `src/test/kotlin/y2026/`.
- **Names:** `lowerCamelCase` for functions, properties and locals; `UpperCamelCase` for classes and objects; `SCREAMING_SNAKE_CASE` only for `const val` and deeply immutable top-level vals. Two-letter acronyms are upper case (`IO`), longer ones capitalized (`Xml`).
- **Once it works**, rename short-lived names that grew (`x`, `y`, `p` for points are fine).
- **Expressions:** expression bodies (`fun part1(input: String) = …`), `when` expressions, string templates instead of `+`.
- **`val` over `var`.** Read-only `List`/`Map` at function boundaries.
- **Trusted input fails loudly with context:** `?: error("bad line: $line")`, `requireNotNull(m) { "…" }`. Avoid `!!`.
- **Tests:** kotlin.test `assertEquals(expected, actual)`, one per part from the example. Backtick names are fine in tests only.

## Strict
- **Model the input:** a `data class` with a `parse` function (companion or top-level) instead of passing `List<List<String>>` around.
- **Instruction sets:** `enum class` / `sealed interface` with an exhaustive `when`.
- **Files:** a helper type that grows or is reused gets its own file, named after it. No `Utils.kt`.
- **Scope functions** (`let`, `also`, `apply`) only when they make the code clearer; no nested `let` chains.
- **Class layout:** properties, init, secondary constructors, functions, companion last.
- **Zero compiler warnings** in `./gradlew build` (unused variables and parameters, deprecated APIs).

## Skip for AoC
KDoc on everything, detekt complexity thresholds (MagicNumber, LongMethod) on puzzle logic, one class per file for tiny private helpers, coroutines/Flow, dependency injection, Android style-guide specifics, Result/Either wrappers for trusted input, interfaces with a single implementation.

## Tooling
- format: `./gradlew ktlintFormat` · lint: `./gradlew ktlintCheck` (style, never fails the build) + `./gradlew build` (warnings, tests)
- No-Gradle alternative: `brew install ktlint`, then `ktlint "src/**/*.kt"` / `ktlint -F "src/**/*.kt"`
