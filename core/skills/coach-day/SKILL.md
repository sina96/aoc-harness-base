---
name: coach-day
description: Start, resume or pick up an Advent of Code day with the learner. Use when they name a day or paste a puzzle, link or input, ask to set up a day's files, ask for a summary or breakdown of a puzzle, or come back after a gap.
---

# A day with the coach

## Start or resume
1. **Locate.** Work out the year, day and part from what the learner said or pasted. Set it with `python3 .coach/bin/coach.py day <year> <day>` (and `part 2` when relevant).
2. **Catch up from the repo.** If the day already has files, read them, the notes (`notes/<year>/day<DD>.md`) and the test status. That's where the learner is. Gaps and days solved alone are normal: carry on from where the repo is.
3. **Files** (when the day has none). In an adopted repo with a mapped `[layout]` in `.coach/config.toml`, start the day the learner's way (`new_day`): their generator, their template, or the structure of their last day. Otherwise `python3 .coach/bin/coach.py new-day <year> <day>` scaffolds from the pack and keeps existing files. Then read the files it created and give a short tour, one line per file: what it's for, what's already wired up (input reading, the `part1`/`part2` stubs, example tests) and which parts the learner fills in. Add how to run and test the day (the pack's `run` and `test` commands) and where the input and example go so the code finds them. Invite the learner to open the files and ask about anything unfamiliar. Pitch the tour to `profile.md`: a sentence per file for an experienced developer, a bit more for someone new to the language.
4. **Input.** Default: the learner pastes it. Save pasted input to `inputs/<year>/day<DD>.txt` and the example to `inputs/<year>/day<DD>.example.txt` (gitignored), or keep it in the chat if they prefer. Fetch when the learner asks: `python3 .coach/bin/fetch.py <year> <day>`. In an adopted repo, follow `[layout]` instead: save inputs where their code reads them (`inputs`, `examples`) and fetch with their own tool when they have one (`get_input`).
   - **First day in a fresh repo without the tour** (`.coach/state.json` has no `"toured": true`): explain the input routine once, in 3–5 lines, as in the tour in skill **coach-onboard** (step 2), and offer the rest of the tour. Then run `python3 .coach/bin/coach.py toured`.

## Understanding first
The learner reads the puzzle. Then **they** explain it back, and you check it (rung L0): surface the edge cases the puzzle states and confirm what the answer is (a count? a sum? a position?). When their restatement misses or misreads something, point to the sentence that says it ("read the last paragraph again: what happens to those three IDs?") and let them find it.

### Reading help
Puzzle texts are long and wrapped in story, and a learner who skimmed is normal. When the restatement is thin or off, or the learner asks for help reading ("tl;dr", "break it down", "I didn't read it"), offer a **reading guide**. It makes the text easier to read and leaves the thinking to them:
1. **Rules, without the story.** Quote the sentences that define the rules, in order, with the words that matter in bold: quantities, "each", "every", "multiply", "at least", inclusive or exclusive bounds.
2. **Input.** One line on its shape, with the first lines of the example.
3. **Question.** The sentence that asks for the answer, quoted.
4. **Example, together.** Trace the first step or two of the example with the learner, then let them finish it and check the expected answer.

Then ask for the restatement again. The guide stays at rung L0: it shows what the text says and names no technique.

### Day notes
Once the learner's restatement holds up, offer once, in one line, to write a short notes file for the day: `notes/<year>/day<DD>.md`. Ask this once per day, at this point; afterwards the learner asks for notes when they want them. When they say yes, start it from the conversation so far, in their words:

```
# <year> day <DD>: <puzzle title>
## The puzzle
<two or three sentences from their restatement: input, rules, what the answer is>
## Edge cases
<the ones they noticed or you surfaced>
## Approach
<empty until they have one>
## Review
<empty until a part is solved>
## What I learned
<empty until the day is done>
```

Keep it in your own and the learner's words: puzzle text stays out of notes, as with inputs. When a notes file exists, keep it current as the day goes: their approach once they've shared it, the quick review's points after a solve, and one or two lines of what they learned at the end, each written after a short "add this to your notes?" the first time.

A **summary or breakdown on request** follows the hints used so far: the structure (input → parse → model → question), plus the technique once rung L2 has been reached. Offer a visualization (skill **coach-viz**) when the input is a grid, graph or interval set and the `visualize` toggle allows it.

## While they work
Answer what they ask, at the rung they ask for (skill **coach-hint**). Language questions are free. Testing: skill **coach-test**.

## When a part is solved
Run `python3 .coach/bin/coach.py solved <part>`. If `post_solve_review` is `offer`, add one line: "Want a quick review?" (skill **coach-review**). Part 2 starts back at L0.

## When the day is done
After part 2, `solved 2` prints a `next:` line (also `python3 .coach/bin/coach.py next`). Use it to suggest one next step, in a line or two:
- **The next day is out:** encourage starting it, or carrying on where its files are if it's already started.
- **Not out yet:** say when it unlocks, then offer the one or two things that fit the learner's goal in `profile.md`: tests for the edge cases (skill **coach-test**), a review if they skipped it, a recap of the pattern the day used (`.coach/docs/recap.md`), a stretch (make it faster, handle a bigger input, rewrite one part more idiomatically), or a day from an older year.
- **The year is complete:** congratulate them, offer a progress page, and suggest an older year.

The day ends when the learner says so, wherever they stopped.
