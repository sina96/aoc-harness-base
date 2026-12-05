# Visual breakdowns and themes

AoC Coach draws puzzles so you can see their structure. It always draws the puzzle's example input, which is small enough to check by hand.

<p align="center">
  <img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/bfs.gif" alt="The example grid explored step by step from S to E" width="760">
</p>

## Inline, in the chat (default)

| Puzzle shape | What you get |
|---|---|
| Grid / simulation | a text grid with a legend; a few steps side by side |
| Graph / state machine / recursion | a small Mermaid diagram |
| Ranges / intervals | an aligned number line or a table |
| Any puzzle | the *input → parse → model → question* pipeline in four lines |

Drawings follow your hint rung. Below L2 they show the shape of the problem, and from L2 on they can show the technique, such as a search spreading from the start.

## HTML pages (on request)

Both pages are single self-contained files that open offline and are gitignored. The day breakdown is saved in the day's folder (`<day folder>/reports/day-<year>-<DD>.html`) when your language gives each day its own folder, and in `.coach/reports/` otherwise. The progress page is saved in `.coach/reports/`. When you finish a day, the coach offers the day breakdown as part of the wrap-up.

**Day breakdown** (*"make an HTML breakdown for today"*):
- your understanding, in your own words;
- the input → parse → model → question pipeline;
- a figure of the example: an animated grid (play/scrub; `?step=N` opens it at a given step), a bar chart for counts and frequencies, or a short text trace;
- hints used, edge cases, concepts touched, and language notes;
- the review of your solution and what you learned, when your notes have them.

**Progress page** (*"show my progress page"*): a calendar per year, parts solved, the hint rungs you used, and your concept log, with several languages side by side if the global profile is on. Meant for sharing.

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/progress-terminal.png" alt="Progress page, terminal theme" width="760"></p>

The agent writes a small JSON data file, and a fixed template and renderer turn it into the page. That keeps the look consistent, costs few tokens, and limits the agent to the content fields. Commands: `python3 .coach/bin/coach.py report day <data.json>` and `… report progress`.

## Themes

<p align="center"><img src="https://raw.githubusercontent.com/sina96/aoc-harness-base/assets/themes.png" alt="The day breakdown in the terminal, blueprint and editorial themes" width="860"></p>

- **terminal** (default): a calm, dark developer-tool look.
- **blueprint**: a cyanotype technical drawing.
- **editorial**: a weekend newspaper puzzle column.

To switch, type `::set theme blueprint`.

- **Your own theme:** put a `.coach/theme.css` in your repo and it replaces the built-in theme. Start from one of [`core/reports/themes/`](../core/reports/themes/): the markup and class names are the theme contract.
- **Previews:** open [`core/reports/prototypes/index.html`](../core/reports/prototypes/index.html) in a browser.
