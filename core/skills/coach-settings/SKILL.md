---
name: coach-settings
description: Show AoC Coach settings and how to change them (mode, toggles, theme, global profile).
disable-model-invocation: true
---

# Settings

1. Show the current state: `python3 .coach/bin/coach.py status`.
2. Explain whatever the learner asks about, using this table:

| Setting | Values | Meaning |
|---|---|---|
| mode | `coach` / `old-school` | old-school: puzzle source is the learner's alone, L5 opens after solving, and hints need an attempt first |
| examples | on / off | add a generic example to explanations |
| follow_up_questions | on / off | end answers with a question |
| visualize | offer / off / always | offering visualizations |
| post_solve_review | offer / off | a one-line review offer after a solve |
| review_depth | quick / thorough | default review depth |
| language_tips | occasional / off / always | point out unidiomatic code while the learner works |
| stuck_nudge | on / off | the rare "you could ask for the next hint" |
| tests | offer / off | test suggestions |
| standards | off / light / strict | language standards in reviews and test help (pack `standards.md`, or your own `.coach/standards.md`) |
| standards_source | skill name | optional external standards skill (e.g. spf13/go-skills' `go`), consulted at strict |
| theme | terminal / blueprint / editorial | HTML report look (or drop a `.coach/theme.css`) |
| global_profile | true / false | share algorithm knowledge and defaults across language repos via `~/.config/aoc-coach/` |

3. **Changes are typed by the learner** as `::mode old-school` or `::set <key> <value>` (e.g. `::set examples on`, `::set theme blueprint`). In Claude Code and Codex a hook applies them. In Pi, `/coach mode …` and `/coach set …` do the same. If no hook is active, the learner runs `python3 .coach/bin/coach.py set <key> <value>` themselves.
