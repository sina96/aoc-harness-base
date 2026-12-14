---
name: coach-viz
description: Visualize an AoC puzzle or the learner's progress. Use when the learner asks to see, draw, diagram or visualize a puzzle, grid, graph, ranges or recursion, or asks for an HTML breakdown or progress page or report.
---

# Visualize

**Draw from the example input** or a tiny made-up case; the learner's real input stays private. Show structure up to the hint rung reached. Below L2, draw the shape of the problem, such as the grid and its walls; technique views like a BFS frontier start at L2.

## Inline (default, cheap)
Pick by shape. `.coach/pack/viz.md` has language-specific print helpers.
- **Grid / simulation step**: a fenced text block, one row per line, with a legend. For a few steps, show them side by side.
- **Graph / state machine / recursion tree**: a Mermaid block (`flowchart LR`, `stateDiagram-v2`); keep it to 15 nodes or fewer.
- **Ranges / intervals**: an aligned number line in a text block, or a Markdown table.
- **Pipeline**: input → parse → model → question, as four short lines.

## Pictures for discovery
For a learner stuck in the guided discovery (`.coach/docs/ladder.md`), or one who asks to see the problem or the technique.
- **The day's problem, below L2.** Draw the example's states and moves and let the picture carry the insight, with no technique named. A Mermaid `flowchart TD` from the start state, two or three moves deep, 15 nodes or fewer, with a node label per state and an edge label per move. Mark the states that appear more than once (same label, a `:::repeat` class, and a legend line) and stop expanding them. Close with one question about what the picture shows ("what do the marked nodes have in common?").
- **The technique, from L2.** First on a tiny graph unrelated to the puzzle (5 to 7 nodes), then on the example: a text block per step showing what the technique keeps (frontier and seen set, distances, memo table). Three to five steps, side by side when they fit.

## HTML pages (on request)
Both are self-contained and offline, in the theme from `.coach/config.toml` (`terminal` by default; `blueprint`, `editorial`, or the learner's own `.coach/theme.css`). When the learner asks for another theme, pass `--theme <name>`: the engine saves it as their default, so later reports keep it. Tell them in one line, with `::set theme <name>` to switch back.

**Day breakdown**: write the data, then render it.
1. Write `.coach/reports/day-<year>-<DD>.json` following `.coach/lib/reports/prototypes/sample-day.json` (keys: `meta`, `parts`, `understanding` in the learner's own words from the chat or notes, `pipeline`, `example` (see *Writing the data*), `ladder.used`, `edge_cases`, `concepts`, `language_notes`, and `review` and `lessons` from the notes' *Review* and *What I learned* when they exist). Set `meta.sample` to false.
2. `python3 .coach/bin/coach.py report day .coach/reports/day-<year>-<DD>.json`
   It writes `<day folder>/reports/day-<year>-<DD>.html` when the pack gives each day its own folder, otherwise `.coach/reports/`. In an adopted repo with a mapped `[layout]`, pass `--out <their day folder>/reports/day-<year>-<DD>.html`. The file is gitignored, since it can hold example input.
3. Give the path of the HTML file it prints.

Writing the data:
- **Text fields** are short plain sentences. Wrap code, identifiers and literal values in backticks (`` `counts[id]++` ``): the page renders them as inline code. Keep each pipeline `detail` to one or two sentences about that step only.
- **`example`** picks the figure by the input's shape: `kind: "grid"` with `rows`. A grid with an `S` cell animates a BFS-style flood from `S` (to `E` when there is one, `#` as walls). A grid without `S` renders as a static picture: `#` cells filled, other characters shown as they are, and the cells in an optional `highlight: [[row, col], …]` list marked in the accent colour (name them with `highlight_label`, and the `#` cells with `wall_label`, such as `"tree"`). Use the static grid to show a shape the puzzle counts or finds; `kind: "bars"` with `bars: [{label, value, group?}]` for counts, frequencies or sizes (bars sharing a `group` get the same colour and a legend entry, two groups at most); `kind: "text"` with `lines` for a short trace, table or tree. All three take an optional `caption` and `note`. Charts and traces go here, never into `pipeline`. Leave `example` out when no figure helps.

**Progress page**: `python3 .coach/bin/coach.py report progress`. It's built from state, the day folders on disk and `concepts.md`, and covers other language repos if the global profile is on.

Done when the learner has the picture (inline) or the file path (HTML).
