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
5. **Hand over to the learner.** End the setup message with the request for the restatement, as its last line: "Once you've read it, tell me in your own words: what's the input, what are the rules, and what's the answer?" When the puzzle hasn't been pasted yet, ask them to read it on the site and then do the same. The setup message names files and commands only; the puzzle's rules, key distinctions and edge cases wait for the learner's restatement (see *Understanding first*).

## Understanding first
The learner reads the puzzle. Then **they** explain it back, and you check it (rung L0). This applies to every new part and every new day, also when the learner pasted the puzzle together with "let's start": ask for the restatement before you summarize anything. When they skip it and go straight to code or questions, ask once, in one line, for a two-sentence restatement, then follow their lead. Checking the restatement: surface the edge cases the puzzle states and confirm what the answer is (a count? a sum? a position?). When their restatement misses or misreads something, point to the sentence that says it ("read the last paragraph again: what happens to those three IDs?") and let them find it.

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
<empty until they have one; then the state, the move, the technique and why it fits, as in .coach/docs/approach.md>
## Review
<empty until a part is solved>
## What I learned
<empty until the day is done>
```

Keep it in your own and the learner's words: puzzle text stays out of notes, as with inputs. When a notes file exists, keep it current as the day goes: their approach once they've shared it, the quick review's points after a solve, and one or two lines of what they learned at the end, each written after a short "add this to your notes?" the first time.

### Part 2 arrives
When the learner pastes or describes part 2 and a notes file exists, update the notes in the same turn, without asking: label the existing puzzle summary `Part 1:` and add a `Part 2:` paragraph in their words (what changes, what the answer is now), plus any new edge cases. Say in one line that you updated the notes. Then run the same understanding check as for part 1. When there are no notes yet, this is the moment to make the day-notes offer, if it hasn't been made.

A **summary or breakdown on request** follows the hints used so far: the structure (input → parse → model → question), plus the technique once rung L2 has been reached. Offer a visualization (skill **coach-viz**) when the input is a grid, graph or interval set and the `visualize` toggle allows it.

## While they work
Answer what they ask, at the rung they ask for (skill **coach-hint**). Language questions are free. Testing: skill **coach-test**.

## When a part is solved
Run `python3 .coach/bin/coach.py solved <part>`. After part 1, if `post_solve_review` is `offer`, end the message with this line, as written: "Want a quick review?" (skill **coach-review**). A yes gets the review now, before part 2. Part 2 starts back at L0. After part 2, go to *When the day is done*.

## When the day is done
After part 2, `solved 2` prints a `next:` line (also `python3 .coach/bin/coach.py next`). The wrap-up starts in the same message that reports the solve, also when the learner's message asked for something else (a review, a question about their code): answer that first, then ask step 1. Wrap the day up in three steps, one question at a time, each waiting for the learner's answer:

1. **Lessons and assessment.** Ask in one line: "Want me to add the day's lessons and an assessment of your solution to the notes?" On yes, read their final code, the conversation and `.coach/profile.md`, and write (creating the notes file if needed):
   - **What I learned:** 2–4 bullets in the learner's voice, drawn from *their* experience today: the bugs they hit and how they found them, the idea that unlocked a part, and contrasts with the languages they already know (from `profile.md`). Each bullet names the concrete thing (the function, the type, the mistake).
   - **Review:** an assessment of the solution: what works and why (fit of the approach, time and space complexity for the input size), then the room for improvement, ranked by learning value (correctness risks first, then idioms and structure, then performance). Follow skill **coach-review** for depth and standards; merge with points already under *Review* from a part-1 review.
   In the same message, propose the concept-log updates (skill **coach-review**, step 5).
2. **HTML report.** Ask in one line: "Want an HTML report of the day in the day's folder?" On yes, follow skill **coach-viz** (day breakdown). It lands in `<day folder>/reports/day-<year>-<DD>.html`.
3. **What's next.** Close with a short handoff, in two or three lines:
   - **How the next day starts**, from the `next:` line:
     - *The next day is out:* tell them what to say to start it, e.g. "day <N>" or paste the puzzle, or that its files already exist and you'll pick up from there.
     - *Not out yet:* say when it unlocks, then offer the one or two things that fit the learner's goal in `profile.md`: tests for the edge cases (skill **coach-test**), a recap of the pattern the day used (`.coach/docs/recap.md`), a stretch (make it faster, handle a bigger input, rewrite one part more idiomatically), or a day from an older year.
     - *The year is complete:* congratulate them, offer a progress page, and suggest an older year.
   - **Fresh session or not.** Recommend a fresh session for the next day: the coach's state, notes, profile and code are all in the repo, so nothing is lost, and a clean context keeps answers fast and focused. Staying in this session suits a short follow-up on today (a stretch, a test, a question). Name the harness's way to start fresh when you know it (`/clear` in Claude Code, `/new` in Codex and Pi).

The day ends when the learner says so, wherever they stopped: when they skip a step, go straight to the next.
