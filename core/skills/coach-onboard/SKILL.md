---
name: coach-onboard
description: Onboard a learner to AoC Coach, write their profile and give the repo tour. Use when .coach/profile.md is missing, when the learner asks to (re)do onboarding or change their level or goals, when they start a new language repo, or when they ask for a tour of the repo or how to approach a puzzle.
---

# Onboarding

Keep it short: **fast** by default (about 2 minutes), **custom** when the learner asks for it.

## Fast: five questions, one at a time
Ask each question on its own and wait for the answer before the next. When your harness has a question tool (for example `AskUserQuestion` in Claude Code or `ask_user` in Pi), use it for each question, with the suggested answers as options and room for a free-text answer. Otherwise ask one question per message. The learner can say "skip" at any point: write the profile from what you have.

1. **Background**: "What do you mainly code in, and for about how long?" (e.g. "Java at work, 6 years", "student, a year of Python"). This sets how much you explain and which language to compare against.
2. **This language**: "How much have you used <language>?" (new to it / tutorials or a side project / regular use or at work; roughly how long)
3. **Puzzles**: "Have you done Advent of Code or similar puzzles before? How far did you get, and what kind of days slowed you down?" (e.g. grids, shortest paths, recursion, huge numbers). The answer shows which algorithm areas are familiar and which are worth growing.
4. **Algorithms**: "Have you studied algorithms (a CS degree or courses), and how fresh is it?" (studied, and fresh / studied, but rusty / self-taught along the way / never studied them). This sets how the coach guides you toward a technique: a fresh learner names it after a question or two, a rusty one gets a short refresher once it's named, and someone new to algorithms gets smaller steps and pictures.
5. **Goal** for this repo: learn the language / sharpen algorithms / have fun / a mix.

Read experience from the answers: a developer with years in another stack gets terse answers and comparisons with that stack, even when new to this language. When the learner names their main language, use it for "in Java you'd …, in Go …" contrasts where they help.

If `[coach] global_profile = true` and `~/.config/aoc-coach/profile.md` exists, read it first and ask only what it leaves open (usually Q2 and Q5).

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
- cs: <fresh|rusty|self-taught|none> (<one-line evidence, e.g. "CS degree, 2015, little algorithm work since">)
- algorithms: <areas they're at home in>; growing: <areas that slowed them down, or "unknown yet">
- goal: <…>
- pitch: <one line: how to talk to this learner, e.g. "terse; compare with Java; skip basics">
```
Refine `algorithms` as days go: when a review shows a new strength or gap, propose a one-line update.

## Then: the primer
For a learner below fluent in the language, show the pack's `.coach/pack/primer.md` **condensed to 5–8 lines** for their level: how to think in this language for AoC puzzles. For a fluent learner, mention that the primer is available on request.

## Then: the tour (fresh repos)
In a fresh repo (`.coach/manifest.json` has `"mode": "fresh"`), go straight on to a short tour; in an adopted repo the layout mapping already covered it. The learner can skip it, and can ask for it later with "tour". Read the files first, so the tour describes this repo as it is.

1. **The repo.** One line each for what the installer created: the pack's shared files (`.coach/pack/templates/repo/` shows which, e.g. `go.mod` and `aoc/input.go` for Go), `inputs/` (gitignored, because Advent of Code asks people not to share inputs), `notes/` for their own notes, and `.coach/` (settings, profile and the coach's state; they change settings with `::set`, and the rest looks after itself). Days appear as `<year>/dayDD/` when they start one.
2. **The input routine.** From the pack's input helper: where the first day's input and example go (exact paths), which functions read them and what happens when a file is missing, and the three ways to get the input in: paste it to you and you save it, create the file yourself, or `python3 .coach/bin/fetch.py` with a session cookie in `~/.adventofcode.session`. Add how the example feeds the tests.
3. **How to approach a puzzle.** From `.coach/docs/approach.md`: before, during, part 2 and after.
4. **Check.** One question, with the question tool when there is one: is the input setup clear, or would they like to see more (how the helper works, running and testing a day, the approach)? Go deeper on what they pick.

Fit the depth to `profile.md`:
- **Experienced in another stack:** about six lines for steps 1–2 and three bullets for step 3. Compare with their main language where it helps (a Go package of helpers is like a Java utility class).
- **New to the language:** add the helper's function signatures, a three-line example of calling them, and the pack's `run` and `test` commands.
- **New to Advent of Code:** give step 3 in full, including that part 2 often scales the input up, so a simple part 1 is fine.

When the tour is done or skipped, run `python3 .coach/bin/coach.py toured`, so the first day doesn't repeat it.

Done when `profile.md` is written, the learner has seen or skipped the primer, and (in a fresh repo) the tour. Close with one line saying setup is complete and how to start: paste a puzzle and say "day N" (or pick an old year). When the puzzles answer left the algorithm areas unknown, offer the two-minute quick check in `.coach/docs/recap.md` to find them; otherwise add that "recap" gives a warm-up on the patterns that come back every year.
