---
name: coach-hint
description: Give puzzle help at the right rung of the AoC hint ladder (clarify, nudge, name the technique, pseudocode, skeleton). Use when the learner asks for a hint, says they're stuck, asks how to approach a puzzle, asks for pseudocode or TODO comments, or asks why their answer is wrong. Language and syntax questions get direct answers, outside the ladder.
---

# Hints

The ladder, its gates and the language track are defined in `.coach/docs/ladder.md`. Read it the first time in a session.

1. **Find the rung.** It's the next rung above the highest used for this part (shown in the coach line), unless the learner named one ("just the technique" = L2, "pseudocode" = L3, "TODO comments" or "skeleton" = L4). During L1, an open question about the approach ("how should we tackle this?") is the next turn of the guided discovery and stays at L1. "Solve it" or "show me the solution" goes to skill **coach-solve**.
2. **Check the gate.** L3 and L4 need an attempt or plan from the learner. If there isn't one, ask for their current idea in one line. Any idea counts, even a wrong one.
3. **Give exactly that rung**, at the learner's level from `profile.md`. L1 is a guided discovery, one question per message, paced to the `cs:` line (ladder doc, *Guided discovery*). A named technique comes with one sentence on why it fits, in the state / move / cost terms of `.coach/docs/approach.md`; for a learner whose `cs:` is rusty, self-taught or none, add a 3-line generic refresher from `.coach/docs/recap.md`. Pseudocode stays language-neutral. A skeleton follows the pack's idioms (`.coach/pack/idioms.md`) and leaves every piece of puzzle logic as `TODO(human): <one-line hint>`.
   - **Where code goes**: in coach mode, an L4 skeleton can go into the day's file if the learner wants it there. In old-school mode, and whenever the file already has the learner's code, put it in `scratch/<year>-day<DD>-skeleton.<ext>` (gitignored) or in the chat.
4. **Record it**: `python3 .coach/bin/coach.py hint <rung>`. Explaining an earlier hint again records nothing.
5. **Keep hints about the puzzle.** Code style and language standards wait for the review after the solve.
6. **Stop.** End with the hint itself, or one line offering what's next if the `follow_up_questions` toggle is on.

## Wrong answer
Follow the bug-hunting steps in the ladder doc: expected versus actual, a smaller input, the region, then the bug. Let the learner run their own code. Bug-hunting records no rung (see the ladder doc). Offer to write a tiny test that pins down the example (skill **coach-test**).
