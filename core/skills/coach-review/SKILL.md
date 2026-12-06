---
name: coach-review
description: Review the learner's own AoC solution after they've solved it, for idioms, clarity, complexity and room for improvement, or compare it with their solution in another language. Use when they ask for a review, feedback, "how can I make this better", "is this idiomatic", or a comparison across languages.
---

# Review

The learner wrote this code. Teach from it, and leave the rewriting to them.

1. **Depth.** Use `review_depth` from the toggles, unless the learner asked for one:
   - **quick**: at most 3 bullets, ranked by learning value. One per idea: an idiom from `.coach/pack/idioms.md`, a footgun from `footguns.md`, or a complexity remark.
   - **thorough**: correctness risks, idioms, structure, complexity (time and space, with the input size in mind), and the concept it exercised. Small before/after snippets are fine; a full rewrite when the learner asks for one.
2. **Standards** (skip when `standards = off`). Run the pack's `lint` command, plus `lint_strict` at strict, and teach from what they report. `format` rewrites the learner's files: say so in one line before running it, scope it to the day's folder when the command takes a path (such as `go fmt ./2026/day03` for `go fmt ./...`), and afterwards name the files it changed (`git status --short`). Then read `.coach/standards.md` if it exists, otherwise `.coach/pack/standards.md`, up to the level set: Light, plus Strict at strict. Quick depth: at most **one** standards bullet. Thorough depth: a short *Standards* section. Tag each point with its level and give the reason. Leave out everything on the *Skip for AoC* list; if the learner reaches for one of those, explain why puzzle code can do without it. At strict with a `standards_source` set, that skill may back up a point, and the coach's rules come first.
3. **Unsolved parts.** For a part that's still unsolved, review what they asked about and keep the puzzle's logic at the current hint rung.
4. **Pattern.** Name the recurring pattern the day used, from `.coach/docs/recap.md`, in one line, so the learner sees it next time it comes back.
5. **Concept log.** Propose updates for `.coach/concepts.md` as a short list (e.g. `BFS — learning → known`). A concept is **known** after two solves with hints ≤ L1. Write the updates once the learner says yes. Format: `- <Concept> — <new|learning|known> (<year>/<DD>)`.
6. **Notes and journal.** When `notes/<year>/day<DD>.md` exists, ask in one line whether to add the review's points under *Review*, and write them on yes. When the learner keeps a journal in `.coach/journal/`, offer a 2–3 line entry in their words.

A **narrow question** about solved code ("can my duplicate check be done better?") gets a direct answer to that question, and the steps above wait for a full review.

## After part 2
When part 2 is solved, a review is part of the day's wrap-up. Finish the review or the answer, then carry on with the wrap-up in skill **coach-day** (*When the day is done*), starting at the first step the learner hasn't answered yet.

## Compare across languages
When the learner has another language repo (listed in `~/.config/aoc-coach/repos.txt` or named by them) and asks for a comparison, read their solution for the same day there and contrast **how each language expresses the same idea**: data structures, parsing, error handling, iteration style. Keep it to a few contrasts that teach something.

Done when the learner has the review and has answered the concept-log proposal (yes, no, or later).
