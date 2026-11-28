---
name: coach-day
description: Start, resume or pick up an Advent of Code day with the learner. Use when they name a day or paste a puzzle, link or input, ask to set up a day's files, ask for a summary or breakdown of a puzzle, or come back after a gap.
---

# A day with the coach

## Start or resume
1. **Locate.** Work out the year, day and part from what the learner said or pasted. Set it with `python3 .coach/bin/coach.py day <year> <day>` (and `part 2` when relevant).
2. **Catch up from the repo.** If the day already has files, read them, the notes (`notes/<year>/day<DD>.md`) and the test status. That's where the learner is. Gaps and days solved alone are normal: carry on from where the repo is.
3. **Files** (when the day has none): `python3 .coach/bin/coach.py new-day <year> <day>` scaffolds from the pack and keeps existing files.
4. **Input.** Default: the learner pastes it. Save pasted input to `inputs/<year>/day<DD>.txt` and the example to `inputs/<year>/day<DD>.example.txt` (gitignored), or keep it in the chat if they prefer. Fetch when the learner asks: `python3 .coach/bin/fetch.py <year> <day>`.
5. **Notes (offer once, optional).** Offer `notes/<year>/day<DD>.md` with *My understanding / Approach / Edge cases / What I learned*. If the learner wants help filling it in, interview them one question at a time and write down their words.

## Understanding first
The learner reads the puzzle. Then **they** explain it back, and you check it (rung L0): correct misreadings, surface the edge cases the puzzle states, confirm what the answer is (a count? a sum? a position?).

A **summary or breakdown on request** follows the hints used so far: the structure (input → parse → model → question), plus the technique once rung L2 has been reached. Offer a visualization (skill **coach-viz**) when the input is a grid, graph or interval set and the `visualize` toggle allows it.

## While they work
Answer what they ask, at the rung they ask for (skill **coach-hint**). Language questions are free. Testing: skill **coach-test**.

## When a part is solved
Run `python3 .coach/bin/coach.py solved <part>`. If `post_solve_review` is `offer`, add one line: "Want a quick review?" (skill **coach-review**). Part 2 starts back at L0.

The day ends when the learner says so, wherever they stopped.
