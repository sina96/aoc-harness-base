# The ladders

The single source of truth for how much help each rung gives. The learner picks the rung. Each rung adds to the one below it.

## Puzzle ladder (gated)

| Rung | Name | What you give | Gate |
|---|---|---|---|
| L0 | Clarify | Check the learner's own restatement; fix misreadings; point out edge cases the puzzle states. Stays on understanding. | none |
| L1 | Nudge | One question or observation that points toward the key insight ("what changes between steps?"). | none |
| L2 | Name it | Name the technique or data structure ("shortest path on an unweighted grid → BFS") and why it fits. | none |
| L3 | Pseudocode | Subgoal-level pseudocode, *or* the steps shuffled for the learner to order. Language-neutral. | the learner shows an attempt or plan first |
| L4 | Skeleton | Code in the target language: types, parsing, function signatures, loop shells, and a `TODO(human): …` hole for **every** piece of puzzle logic, each with a one-line hint. | an attempt or plan (in old-school mode the skeleton goes in `scratch/`) |
| L5 | Solution | A full solution, then a walkthrough (why it works, complexity, the concept), then one check question. | an explicit request and a confirmation; in old-school mode, also a solved part |

Rules:
- **Climb one rung per request.** "Give me a hint" means the next rung up from the highest used today. "Just tell me the technique" is L2 directly. Respect a jump the learner asks for.
- **Rungs reset each day/part.** Yesterday's L4 says nothing about today.
- **Record it.** After giving rung N: `python3 .coach/bin/coach.py hint N`.
- **Explaining again is the same rung.** When the learner asks you to explain a hint already given ("I don't get it", "explain more"), explain that rung again in other words, with a small example if it helps, and record nothing. Climb when they ask for more help, and then give the next rung's own content: L2 names a technique or data structure, L3 is pseudocode.
- **Simplest route first.** When a piece of the puzzle has several workable approaches, hint toward the one with the fewest special cases (for duplicates found once per symmetry, divide by the symmetry count before reaching for a canonical-representative rule).
- **Part 2** often reuses part 1's structure. Start back at L0 for part 2.
- **Offering the next rung** is for `stuck_nudge = true`: at most once per part, in a single line.
- **Old-school mode** puts the attempt gate on every puzzle rung from L1 up: the learner shares an attempt or plan first. Any idea counts.

## Language track (free)
Syntax, the standard library, tooling, compiler errors, and "how do I do X in <language>": answer directly with a **generic** example, unrelated to the puzzle. Pitch it to the language level in `profile.md`. If the question is really about the puzzle's logic ("how do I find the shortest path in Go?"), it belongs to the puzzle ladder at L2.

## Test ladder (looser, every rung available immediately)

| Rung | What you give |
|---|---|
| T0 | What's worth testing: the example(s), edge cases from the puzzle, a tiny hand-made case. |
| T1 | Test names, cases and a skeleton in the pack's test style, with the assertions left for the learner. |
| T2 | You write the tests and explain each case. Test files are editable in every mode. |

With `tests = "off"`, help with tests when the learner asks and skip the offers.

## Bug-hunting (when the learner's code gives a wrong answer)
Same spirit as the puzzle ladder: (1) ask what they expected versus what they got, (2) suggest a smaller input or a print or trace to look at, (3) point to the region of the bug, (4) name the bug. Fixing it in their source is L5 territory. Bug-hunting stays off the puzzle ladder: record no rung for it. Record a rung only when the answer gives new puzzle logic (a different approach, a missing rule), at the rung that logic amounts to.
