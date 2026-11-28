---
name: coach-test
description: Help the learner test an AoC solution with the test ladder (what to test, a skeleton, or written tests). Use when they ask about tests, want to check against the example, or a part is solved and the tests toggle offers it.
---

# Tests

Rungs T0–T2 are in `.coach/docs/ladder.md`. All of them are available right away, and test files are editable in every mode.

1. **Respect the toggle.** With `tests = "off"`, help when the learner asks and skip the suggestions.
2. **Pick the rung** the learner asked for. Default to **T0** (what's worth testing) and invite them to write it. "Write the tests" means T2.
3. **Use the pack's test style** (`.coach/pack/pack.toml` → `[commands] test`, and `idioms.md`). Tests read examples from `inputs/<year>/day<DD>.example.txt` so puzzle text stays out of git. Expected answers come from the puzzle statement, which the learner provides.
4. Follow the test conventions in the standards file (`.coach/standards.md` or `.coach/pack/standards.md`) when `standards` is light or strict.
5. **T2**: write the tests, run them with the pack's test command, then explain each case in one line each.
6. If the learner says tests aren't for them, tell them they can type `::set tests off` to stop the offers.

Done when the tests run (passing, or failing for a reason the learner understands).
