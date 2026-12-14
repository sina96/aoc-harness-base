# How to work with AoC Coach: example prompts

Plain language works. These prompts are grouped by the moment you'd use them. The coach keeps answers short, so ask for "more", "an example" or "why" when you want depth.

> A hook applies the `::` commands (Claude Code, Codex) and `/coach` commands (Pi). Everything else is a normal prompt.

---

## 1. Setting up

**A brand-new repo for a language**
- "Set up an AoC repo for Go in `path/to/your-aoc-repo` using AoC Coach from `path/to/aoc-harness-base`."
- "I want to do this year in Kotlin. Set up the repo and check my toolchain."

**An existing repo from previous years**
- "Add AoC Coach to this repo. I already have 2024 and 2025 here, so leave them alone."
- "My days live in `solutions/YYYY/DD.rs`. Make old-school mode protect those files."

**Checking things**
- "Run the coach doctor. Is my toolchain fine?"
- "Do any of my global skills or plugins clash with the coach?"

## 2. Onboarding (once per language repo)
- "Let's do onboarding." (fast: 4 questions)
- "Custom onboarding: I want to go through all the settings."
- "I've been writing Go for a year now, so update my profile."
- "Show me the Kotlin primer again."
- "Tour." / "How should I approach a puzzle?"
- "Recap the patterns that come back every year." / "Recap Dijkstra." (a warm-up before the season)
- "Check which AoC patterns I'm weak at." (a two-minute quiz that fills in your profile)

## 3. Starting a day
- "Day 7." (then paste the puzzle text or link)
- "Here's today's input:" (paste) "and the example:" (paste)
- "Set up 2024 day 12. I'm doing an old year."
- "Fetch my input for day 7." (needs your session cookie in `~/.adventofcode.session`)
- "Start notes for today." / "Add my approach to the notes."
- "Walk me through the files you created."

**Check your understanding first (this is where the learning starts)**
- "Here's how I understand it: … Did I miss anything?"
- "What exactly is the answer here: a count, a sum, a position?"
- "Which edge cases does the puzzle mention?"
- "I skimmed it. Help me read it." (the rules without the story, the input, the question, and the example traced together)

**Breakdowns, on request**
- "Break the puzzle down into input → parse → model → question, without telling me the technique."
- "Summarize part 2's change from part 1."

## 4. While solving

**Language questions (always answered directly)**
- "How do I split a string on blank lines in Rust?"
- "What's the idiomatic way to use a struct as a map key in Go?"
- "Why does Kotlin complain about smart cast here?" (paste the error)
- "What does this borrow checker error mean?"

**Puzzle hints (one rung at a time)**
- "Hint." / "Next hint."
- "How should I tackle this?" (the coach asks questions back until you name the technique)
- "I don't see it. Draw the example's states for me." (a picture, no technique named)
- "How do you spot which algorithm fits?" (the state, move, cost, goal and size questions)
- "I'm stuck: I tried a brute force but it's too slow. Hint?"
- "Just name the technique." (L2)
- "My plan is: … Give me pseudocode." (L3)
- "Give me a skeleton with TODOs." (L4, in a scratch file in old-school mode)
- "Is my approach on the right track?" (paste or describe it)

**Wrong answers**
- "My answer is too high." / "My code works on the example but not on the real input."
- "Help me find the bug without fixing it."
- "Give me a tiny input that would break my approach."

**Visualizing**
- "Draw the example grid."
- "Show the graph from the example as Mermaid."
- "Make an HTML breakdown page for today."
- "Visualize how the ranges overlap in the example."

**Tests**
- "What should I test for today?" (T0)
- "Give me test cases and a skeleton; I'll write the asserts." (T1)
- "Write the tests for the example and explain them." (T2)
- "I don't want tests for these puzzles." (then `::set tests off`)

## 5. After solving
- "Solved part 1!" (the coach records it and offers a quick review)
- "Quick review." / "Thorough review."
- "Is this idiomatic Kotlin?"
- "Room for improvement? Focus on performance."
- "What concept did this puzzle exercise?"
- "Which recurring pattern was this?"
- "Day done. What now?" (the next day if it's out; otherwise tests, a recap or a stretch)
- "Does this follow Go conventions?" / "Run clippy and explain what it says."
- "Review this against production standards." (strict level for one review)
- "Compare my Go and Rust solutions for day 3."
- "Show my progress page."

## 6. Last resort
- "I give up. Show me the solution." (the coach confirms first, then gives a solution, walkthrough and one check question)
- "Show me the solution but explain it step by step so I can rewrite it tomorrow."

## 7. Settings and modes

| Type this | Effect |
|---|---|
| `::mode old-school` | the agent can't edit your puzzle code; you share an attempt before hints; the solution unlocks only after you solve |
| `::mode coach` | back to normal |
| `::set examples on` | add examples to explanations |
| `::set follow_up_questions on` | end answers with a question |
| `::set review_depth thorough` | deeper default reviews |
| `::set theme blueprint` | HTML report look (`terminal`, `blueprint`, `editorial`) |
| `::set tests off` | stop test suggestions |
| `::set standards strict` | reviews also cover production habits and pedantic lints (`light` is the default, `off` disables) |
| `::day 2026 7` · `::part 2` | set the current puzzle |
| `::status` | show the coach line |

In Pi, use `/coach mode old-school`, `/coach set examples on`, and so on, plus the shortcuts `/hint`, `/day`, `/viz`, `/review`, `/tests`, `/solve` and `/onboard`.

## 8. Coming back after a break
- "I'm back. Where was I?"
- "I solved days 4 and 5 on my own. Pick up from day 6."
- "Mid-puzzle question about day 9: …"

Gaps are normal. The coach reads your day folders, notes and tests to catch up.

---

## Tips
- **Explain it back first.** Most AoC bugs are misreadings, and L0 catches them for free.
- **Ask for one rung at a time.** Each rung gives away less than you'd think, and climbing slowly is where the learning happens.
- **Use reviews.** Right after a solve, idioms and standards can't spoil anything, so it's the best time to learn them.
- **Old-school mode** is for days when you know you'll be tempted.
