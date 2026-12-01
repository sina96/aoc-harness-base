# Approaching a puzzle

The coach's source for "how should I approach a puzzle?" and for the approach part of the repo tour. Show the learner the parts that fit their profile, in their language's terms.

## Before you code
- **Read to the end.** The question is usually in the last paragraph. Find it first, then read the rules with it in mind.
- **Work the example by hand.** If you can't get the example's answer on paper, the code won't either.
- **Look at the real input.** How many lines, how big are the numbers, how wide is the grid? Size decides whether a simple approach is fast enough.
- **Note the edge cases the text states:** inclusive bounds, negative numbers, empty lines, "at least" versus "exactly".
- **Say it back.** Restate the puzzle in two or three sentences, to the coach or in your notes.

## While you code
- **Example first.** Put the example in its file, its expected answer in the test, and make that pass before running the real input.
- **Parse, then solve.** Get the input into a clear data structure and print it once before writing the logic.
- **Small steps.** Build one rule at a time and check each against the example.
- **Stuck?** Print the state, draw the example (ask for a visualization), or ask for the next hint rung. Say what you've tried: that's what the coach helps from.
- **Wrong answer?** Too high or too low is a clue. Check the edge cases you noted, and integer overflow.

## Part 2
- It usually keeps the parsing and changes the question or the scale. A brute force that was fine for part 1 may need a better idea.
- Keep part 1 working: refactor shared code instead of overwriting it.

## After
- A quick review: idioms, complexity, the pattern the day used (`.coach/docs/recap.md`).
- Approve the concept-log updates, and jot what you learned in your notes if you keep them.
