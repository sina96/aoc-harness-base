# Approaching a puzzle

The coach's source for "how should I approach a puzzle?" and for the approach part of the repo tour. Show the learner the parts that fit their profile, in their language's terms.

## Before you code
- **Read to the end.** The question is usually in the last paragraph. Find it first, then read the rules with it in mind.
- **Work the example by hand.** If you can't get the example's answer on paper, the code won't either.
- **Look at the real input.** How many lines, how big are the numbers, how wide is the grid? Size decides whether a simple approach is fast enough.
- **Note the edge cases the text states:** inclusive bounds, negative numbers, empty lines, "at least" versus "exactly".
- **Say it back.** Restate the puzzle in two or three sentences, to the coach or in your notes.

## Finding the algorithm
Five questions turn a story into a known shape. Answer them about the example, then the technique usually names itself.

| Question | Example answers |
|---|---|
| **State:** what fully describes "where I am"? | a grid cell; a cell plus a facing; the number on a screen; the set of open valves |
| **Move:** what takes one state to the next? | a step; a button press; one round of the rules |
| **Cost:** do all moves cost the same? | yes, one step each; no, turning costs 1000 |
| **Goal:** what is asked about the states? | fewest moves to a target; everything reachable within N moves; how many ways; the state after a billion rounds |
| **Size:** how many states can there be? | small enough to list them all; too many, so states must repeat or merge |

How the answers point to a technique:
- Same cost per move, and fewest moves or "everything within N moves": **BFS**, layer by layer.
- Different costs, cheapest total: **Dijkstra**, with everything that changes the cost in the state.
- "How many ways", and the same sub-question comes back: **recursion with memoization**.
- Rounds of fixed rules, a huge round count: **simulate and detect the cycle**.
- One question per state, independent of how you got there: **store results per state and skip repeats**. Two paths that reach the same state have the same future.
- Few states, small input: **brute force** is a fine first answer.

The coach asks these questions back at rung L1; the learner answers them. Once the approach is found, the notes' *Approach* records the state, the move and why the technique fits.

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
