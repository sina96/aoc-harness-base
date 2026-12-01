---
name: coach-onboard
description: Onboard a learner to AoC Coach and write their profile. Use when .coach/profile.md is missing, when the learner asks to (re)do onboarding or change their level or goals, or when they start a new language repo.
---

# Onboarding

Keep it short: **fast** by default (about 2 minutes), **custom** when the learner asks for it.

## Fast: four questions, one at a time
Ask each question on its own and wait for the answer before the next. When your harness has a question tool (for example `AskUserQuestion` in Claude Code or `ask_user` in Pi), use it for each question, with the suggested answers as options and room for a free-text answer. Otherwise ask one question per message. The learner can say "skip" at any point: write the profile from what you have.

1. **Background**: "What do you mainly code in, and for about how long?" (e.g. "Java at work, 6 years", "student, a year of Python"). This sets how much you explain and which language to compare against.
2. **This language**: "How much have you used <language>?" (new to it / tutorials or a side project / regular use or at work; roughly how long)
3. **Puzzles**: "Have you done Advent of Code or similar puzzles before? How far did you get, and what kind of days slowed you down?" (e.g. grids, shortest paths, recursion, huge numbers). The answer shows which algorithm areas are familiar and which are worth growing.
4. **Goal** for this repo: learn the language / sharpen algorithms / have fun / a mix.

Read experience from the answers: a developer with years in another stack gets terse answers and comparisons with that stack, even when new to this language. When the learner names their main language, use it for "in Java you'd …, in Go …" contrasts where they help.

If `[coach] global_profile = true` and `~/.config/aoc-coach/profile.md` exists, read it first and ask only what it leaves open (usually Q2 and Q4).

## Custom adds
- Toggles (see `.coach/config.toml` `[toggles]`): examples, follow-up questions, visualize, post-solve review and its depth (quick/thorough), language tips, stuck nudge, tests.
- Old-school mode exists: say what it does in one line. The learner turns it on with `::mode old-school` if they want it.
- Privacy: commit the journal? commit `notes/`? (`.gitignore` already covers profile, state, inputs and reports.)
- Global profile: keep algorithm knowledge and defaults in `~/.config/aoc-coach/profile.md` so other language repos can reuse them. Opt-in.
- Report theme: terminal (default), blueprint or editorial.
- Language standards in reviews: off / light (default: idioms that matter for puzzle code) / strict (production habits, pedantic lints). A house style can go in `.coach/standards.md`.

The learner changes settings: give them the `::set key value` lines to type, or edit `config.toml` once they've said yes to each value.

## Write `.coach/profile.md`
Use this shape and keep it under 25 lines:
```
# Learner profile
- background: <main language or stack, about how long>
- language: <lang> — <new|beginner|working|fluent> (<one-line evidence>)
- puzzles: <first time|some years|veteran> (<how far they got>)
- algorithms: <areas they're at home in>; growing: <areas that slowed them down, or "unknown yet">
- goal: <…>
- pitch: <one line: how to talk to this learner, e.g. "terse; compare with Java; skip basics">
```
Refine `algorithms` as days go: when a review shows a new strength or gap, propose a one-line update.

## Then: the primer
For a learner below fluent in the language, show the pack's `.coach/pack/primer.md` **condensed to 5–8 lines** for their level: how to think in this language for AoC puzzles. For a fluent learner, mention that the primer is available on request.

Done when `profile.md` is written and the learner has seen or skipped the primer. Close with one line saying setup is complete and how to start: paste a puzzle and say "day N" (or pick an old year). When the puzzles answer left the algorithm areas unknown, offer the two-minute quick check in `.coach/docs/recap.md` to find them; otherwise add that "recap" gives a warm-up on the patterns that come back every year.
