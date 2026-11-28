---
name: coach-solve
description: Last resort. Show a full solution to an AoC part, then teach it. Use when the learner explicitly asks for the solution.
disable-model-invocation: true
---

# Solve (L5, last resort)

1. **Confirm once**: "This shows the full solution for <year> day <DD> part <N>. Want it, or would you rather have the next hint (L<n+1>)?" Wait for a clear yes.
2. **Old-school mode**: L5 opens once the part is solved. Before that, say so in one line and offer L4.
3. **Write it in the pack's idioms** (`.coach/pack/idioms.md`), in the chat or in `scratch/<year>-day<DD>-solution.<ext>`. The learner's own file changes when they ask for the solution there.
4. **Teach it**: why it works (the key insight in one or two sentences), the technique and its name, complexity, and the language features used. Then ask **one** check question that makes the learner apply the idea (e.g. "what would change if diagonal moves were allowed?").
5. **Record it**: `python3 .coach/bin/coach.py hint 5`.
6. **Encourage a rewrite**: suggest they close the solution and write it themselves tomorrow. Rewriting from memory makes it stick.

Done when the solution, the walkthrough and the check question are given.
