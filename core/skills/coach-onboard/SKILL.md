---
name: coach-onboard
description: Onboard a learner to AoC Coach and write their profile. Use when .coach/profile.md is missing, when the learner asks to (re)do onboarding or change their level or goals, or when they start a new language repo.
---

# Onboarding

Keep it short: **fast** by default (about 2 minutes), **custom** when the learner asks for it.

## Fast: four questions, asked together in one message
1. **Language**: "In <language>, could you read a file, split it into lines and parse numbers without looking anything up?" (no / with lookups / yes, easily; also: have you shipped real code in it?)
2. **Algorithms**: "Do these ring a bell: BFS, memoization, Dijkstra, interval merging?" (none / some / all, and comfortable)
3. **Advent of Code**: "Have you done AoC (or similar puzzles) before? About how far did you get?"
4. **Goal** for this repo: learn the language / sharpen algorithms / have fun / a mix.

If `[coach] global_profile = true` and `~/.config/aoc-coach/profile.md` exists, read it first and ask the remaining questions (usually Q1 and Q4).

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
- language: <lang> — <beginner|working|fluent> (<one-line evidence>)
- algorithms: <new|some|solid> (<which ones they recognised>)
- aoc: <first time|some years|veteran>
- goal: <…>
- pitch: <one line: how to talk to this learner, e.g. "terse; name idioms; skip basics">
```

## Then: the primer
For a learner below fluent in the language, show the pack's `.coach/pack/primer.md` **condensed to 5–8 lines** for their level: how to think in this language for AoC puzzles. For a fluent learner, mention that the primer is available on request.

Done when `profile.md` is written and the learner has seen or skipped the primer. Close with one line saying setup is complete and how to start: paste a puzzle and say "day N" (or pick an old year).
