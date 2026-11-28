# 02 — Pedagogy: designing an AI coding agent as an Advent of Code tutor

Research date: 2026-11-28. Sources are cited inline. Where a claim comes from a secondary summary and not the primary paper, it is marked *(secondary)*.

---

## TL;DR (design conclusions)

1. **Guardrails decide whether AI helps or hurts learning.** An unrestricted GPT-4 raised practice scores but cut later exam scores by 17%. A tutor-prompted version left exam scores about equal to having no AI at all ([Bastani et al., PNAS 2025](https://papers.ssrn.com/abstract=4895486)). Anthropic's own RCT found the same pattern: AI help cut library mastery by about 17%, and *how* people used it mattered more than *whether* they used it ([Anthropic 2026](https://www.anthropic.com/research/AI-assistance-coding-skills)).
2. **Default to Socratic, and let the learner pull help.** Climb a hint ladder one rung at a time. Ask for an attempt or an explanation before the more revealing rungs, because learners otherwise click straight to the "bottom-out hint" ([Aleven et al. review](https://typeset.io/pdf/help-helps-but-only-so-much-research-on-help-seeking-with-3nwq0kjvus.pdf)).
3. **Guard the algorithm, not the syntax.** High-level hints often fail novices who need next-step or syntax help, and concrete code examples work better ([Xiao, Hou & Stamper, CHI EA '24](https://arxiv.org/abs/2404.02213)). Give language and syntax help freely using *generic* examples. Gate hints about the puzzle's *algorithm*.
4. **Calibrate on two separate axes: language skill and algorithm/DSA skill.** Because of the expertise-reversal effect, guidance that helps novices hinders experts ([Kalyuga 2007](https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf)). So verbosity should *drop* as expertise rises, separately on each axis.
5. **Follow AoC's rules.** Wastl's answer to "Should I use AI to solve AoC puzzles?" is "**No.** If you send a friend to the gym on your behalf, would you expect to get stronger?" ([AoC About](https://adventofcode.com/2026/about)). A tutor that keeps the human as the solver fits the spirit of that answer. A solver does not. **Never commit puzzle text or inputs to a public repo.**

---

## 1. Evidence from deployed AI tutors

| System | Guardrails / design | What worked | What failed / caveats |
|---|---|---|---|
| **CS50 Duck (Harvard)** — [Liu et al., SIGCSE 2024](https://cs.harvard.edu/malan/publications/V1fp0567-liu.pdf), [CS50 docs](https://cs50.readthedocs.io/cs50.ai/) | GPT-4 behind a system prompt with "pedagogical guardrails" meant to guide students to answers, not give them. Answers course questions only. Has "explain highlighted code" and style advice. Rate-limited with regenerating "hearts" ([Yale Daily News](https://yaledailynews.com/?p=183696)). Other AI tools are banned by course policy. | Students said it "never explicitly gives you the answer… but it guides you" ([Harvard SEAS](https://seas.harvard.edu/news/quacking-computer-programming)). It gives 24/7 help, and office-hours load fell. | The SEAS article reports no measured learning outcomes. Rate limits and a course-wide policy did part of the guarding, alongside the prompt. |
| **Khanmigo (Khan Academy)** | Prompts keep the tone encouraging and withhold the answer. A hidden "math agent" checks correctness ([Khan blog](https://blog.khanacademy.org/?p=21314)). | When students engaged, it probed their reasoning and pushed back on fallacies ([Sal Khan note](https://blog.khanacademy.org/khanmigos-first-chapter-changed-how-i-think-about-ai-a-note-from-sal-khan/)). | Math errors, such as rejecting correct answers. With long prompts, the model "starts randomly ignoring different parts of the instructions" ([The 74](https://www.the74million.org/article/khan-academy-artificial-intelligence-promise-kristen-dicerbo/)). An RCT found modest gains and low engagement ([Hechinger](https://hechingerreport.org/proof-points-khanmigo-math-ai-tutor/)). Lesson: the tutor must be woven into the task, not "sit next to" it. |
| **ChatGPT Study Mode** (Jul 2025) — [OpenAI](https://openai.com/index/chatgpt-study-mode/) | System instructions only, no new model. Uses Socratic questions, hints and self-reflection prompts, scaffolded chunks, level-personalisation from "questions about skill and memory", and knowledge-check quizzes. | Designed with educators. Pitched to the learner's level. | OpenAI admits "inconsistent behavior and mistakes across conversations". The user can toggle it off at any time, so the guardrail is soft. |
| **Claude Learning mode** — [Claude for Education, Apr 2025](https://www.anthropic.com/news/introducing-claude-for-education); [Claude Code output styles](https://code.claude.com/docs/en/output-styles) | Claude.ai: asks how *you* would approach the problem, tests understanding, and highlights the principles. Claude Code "Learning" style: does routine code itself and leaves the **design-decision** pieces as `TODO(human)` with Context / Your Task / Guidance, then *stops and waits*, then gives one Insight on the human's code. | `TODO(human)` is a concrete, low-friction scaffold that maps directly onto our L4. | The docs say an output style is an instruction, "nothing enforces it". Hard rules belong in hooks. |
| **Google LearnLM** — [tech report](https://arxiv.org/html/2412.16429), [pedagogy framework](https://services.google.com/fh/files/misc/googlespedagogicalframework.pdf) | Five principles: **inspire active learning** (practice, healthy struggle, timely feedback), **manage cognitive load**, **adapt to the learner**, **stimulate curiosity**, **deepen metacognition**. Framed as "pedagogical instruction following", meaning the system prompt specifies the teaching behaviour. | A good rubric for evaluating tutor turns. | No independent evaluation found. |
| **CodeHelp** — [Liffiton et al. 2023](https://arxiv.org/abs/2308.06921) | Answers programming questions only. Code blocks are stripped from responses *(secondary)*. A "sufficiency check" asks for more context when the question is under-specified *(secondary)*. | Students and instructors found it helpful (52 students, 12 weeks). | Stripping all code also blocks legitimate syntax help. |
| **CodeAid** — [Kazemitabaar et al., CHI 2024](https://arxiv.org/abs/2401.11314) | The LLM writes code internally, and a second call converts it to **pseudocode with hover-explanations**. Students never see raw solution code. About 700 students. | Used mainly for concepts and debugging. Almost never leaked code ([Henley blog](https://austinhenley.com/blog/codeaid.html)). | Some answers were incorrect. Some educators said that when the *algorithm* is the learning goal, pseudocode itself gives too much away. A minority of students still went to ChatGPT. |

**What studies of usage logs show:**
- About **47% of student conversations with Claude were "direct"**: the student wanted answers or content with little back-and-forth ([Anthropic Education Report](https://www.anthropic.com/research/anthropic-education-report-how-university-students-use-claude)). Without a design that discourages it, students drift into delegating the work.
- Anthropic's RCT with 52 mostly junior engineers learning the Trio library ([paper](https://www.arxiv.org/pdf/2601.20245)) sorted users into patterns. **Low-scoring patterns (24–39%)**: *AI delegation*, *progressive reliance* (a few questions, then hand everything over), and *iterative AI debugging*. **High-scoring patterns (65–86%)**: *conceptual inquiry only*, *code + explanation*, and *generate-then-comprehend* (ask follow-ups about the generated code). Implication: when the tutor does produce code, it should immediately ask comprehension questions about it.

**Guardrail patterns worth copying:**
1. A system prompt that states the role ("guide, don't solve") and that is **short**. Khan found long prompts get partially ignored.
2. **Pull, don't push:** reveal more only when the learner explicitly asks, and one level at a time.
3. **Attempt-before-hint:** ask "what have you tried / what do you think happens" before rungs L3 and up. This is self-explanation, and it also slows down hint-gaming.
4. **Transform before reveal:** show pseudocode, generic examples, or code with holes, not the solution itself (CodeAid, `TODO(human)`).
5. **Correctness backstop:** verify against the puzzle's examples and tests before claiming a hint is right (Khan's math agent). In AoC, the worked example in the puzzle is a free oracle.
6. **Transparency and control:** the learner can always see and change the hint level (CodeAid design consideration 4).
7. **Hard enforcement where it matters** (for example, never writing into `solution.*` before L5) goes in hooks, not prose.

---

## 2. Learning-science basis for hint levels

- **Cognitive load theory and the worked-example effect.** Novices learn more from studying worked examples than from unguided problem solving. **Fading**, meaning gradually removing the worked steps, beats both, and *adaptive* fading beats fixed fading ([Salden et al. 2010](https://link.springer.com/doi/10.1007/s11251-009-9102-0)).
- **Expertise-reversal effect.** As expertise grows, the same detailed guidance becomes redundant and *hurts* ([Kalyuga et al. 2003](https://en.wikipedia.org/wiki/Expertise_reversal_effect); [Kalyuga 2007](https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf)). So scaffolding level and verbosity have to be per-learner and per-topic.
- **Productive failure / productive struggle.** Trying to solve a problem *before* instruction beats instruction-first. Sinha & Kapur's meta-analysis of 53 studies reports g≈0.36 unadjusted, and larger with high-fidelity designs ([RER 2021](https://ouci.dntb.gov.ua/works/4KnMgZq7)). The exceptions are very young learners and domain-general skills. *Implication: let the learner attempt first, then teach the concept, and don't open with L2.*
- **Parsons problems.** Ordering shuffled code lines takes significantly less time than writing or fixing equivalent code, with no significant difference in learning ([Ericson, Margulieux & Rick, Koli 2017](https://doi.org/10.1145/3141880.3141895); [summary](https://www.codio.com/blog/parsons-problems)). This makes them a cheap rung between pseudocode and full code.
- **Subgoal labels.** Labelling the steps of a solution ("parse → build graph → search → aggregate") improves performance and reduces failure and drop rates ([Morrison et al. SIGCSE 2016](https://dblp.uni-trier.de/rec/conf/sigcse/MorrisonMEG16.html); [Margulieux et al. 2020](https://link.springer.com/content/pdf/10.1186/s40594-020-00222-7.pdf)). In this ladder, pseudocode is effectively a subgoal outline.
- **Hint abuse.** In cognitive tutors, students skimmed 68% of non-final hint levels in under 1 second to reach the bottom-out hint. "Gaming the system" is the off-task behaviour most strongly linked to reduced learning ([Baker et al. 2004](https://www.cs.cmu.edu/~rsbaker/BCK2004MLFinal.pdf); [LearnLab wiki](https://learnlab.org/research/wiki/index.php/Help_abuse)). Bottom-out hints can still teach when treated as worked examples, which argues for L5 always coming with a walkthrough and a follow-up exercise.
- **LLM hint granularity.** In a four-level LLM "Hint Factory" study, high-level natural-language hints were "helpless or even misleading" for next-step and syntax questions, while *code examples with inline comments* worked best for novices ([Xiao et al. 2024](https://arxiv.org/abs/2404.02213)). Content, format and granularity should be tailored.

### Proposed escalation ladder

The ladder has two tracks. Track A (the puzzle's *algorithm*) is gated. Track B (the *language*: syntax, standard library, idioms, tooling, error messages) is generous, but always uses generic examples rather than puzzle code.

| Level | Name | What the agent does | Typical output size |
|---|---|---|---|
| **L0** | Clarify | Ask the learner to restate the task, the input format and what Part 1 asks. Walk through the given example by hand together. Fix misreadings. Often the bug is in the reading. | 1–3 questions |
| **L1** | Nudge | Socratic questions about structure: "What is the *state*? What changes each step? What's the size of the input? What would brute force cost?" Point at a property of the example. | 1–2 questions |
| **L2** | Name the concept | Name the technique (for example, "this is shortest-path on a grid with extra state") and say *why* it fits. Link to the concept map. Optionally give a micro-lesson on a **generic** toy problem. | short paragraph |
| **L3** | Plan | Give a subgoal outline or pseudocode for the part asked about, *or* a Parsons-style shuffled list of steps to order. Learner-chosen: one part or the whole. | 5–15 lines |
| **L4** | Scaffold | Write a skeleton in the target language: parsing done, function signatures and types in place, and the core logic left as `TODO(human)` with Context / Task / Guidance (the Claude Code Learning-style pattern). Then stop and wait. | file with holes |
| **L5** | Solve + teach | Give a full solution, a line-by-line walkthrough, complexity analysis, and 2–3 comprehension questions (generate-then-comprehend). Suggest a variant or re-implementation from memory later. Mark the concept as "learning (L5)". | full |

**Escalation rules:**
- **Pull-only.** Escalate when the learner asks ("hint", "more", or an explicit level like "L3"), or offer it *as a question* when stuck signals appear: more than about 20–30 minutes without progress, the same failure repeated twice, a wrong answer on the example, or frustration. Never jump straight to L5 by default. Skipping rungs is allowed only if the learner names the level.
- **Attempt-gate before L3 and L5.** Ask for the learner's current idea or code, or a one-sentence explanation of what they've tried. For L5, ask for explicit confirmation ("This will show the full solution. Proceed?").
- **Start level depends on the profile.** Experts start at L1 with terse output. Novices in algorithms may legitimately start with L2 plus a worked example, because the worked-example effect favours novices.
- **De-escalate after a breakthrough.** Hand control back as soon as the learner is moving (fading).
- **Part 2 cue.** AoC Part 2 often blows up the scale. The first L1 for Part 2 is usually "Will your Part 1 approach scale? Estimate the work."
- **Debugging sub-ladder.** (1) Ask for the expected vs actual output on the example. (2) Ask the learner to predict the value of a variable at a point. (3) Narrow down to a region or function. (4) Name the bug class (off-by-one, aliasing, overflow, wrong neighbor set). (5) Show the fix and explain it.

---

## 3. Learner modelling and calibration

### Dimensions to capture
1. **General programming experience**: years, and the languages they are fluent in.
2. **Target-language proficiency** (0 none · 1 syntax basics · 2 can write small programs with docs · 3 idiomatic · 4 expert), plus a "nearest known language" to build analogies from (for example, "Rust traits ≈ Go interfaces + generics").
3. **Algorithms/DSA knowledge per concept**, from the concept map in §5: each concept is *unknown / heard-of / can-apply-with-help / can-apply-unaided*.
4. **AoC experience**: years played, and typical day reached.
5. **Goal for this run**: learn the language · learn algorithms · finish all days · speed · fun / idiomatic elegance. This changes which track to guard (for example, if the goal is "learn Rust", the algorithm can be revealed sooner, but the Rust code should stay with the learner).
6. **Preferences**: maximum hint level allowed without asking, time budget per day, verbosity (terse / normal / detailed), and whether to explain idioms proactively.

### Onboarding self-assessment (about 2 minutes)
Self-ratings are poorly calibrated, so use **behaviour-anchored** items:
- "In *language X*, could you, without looking things up: read a file into lines? Define a struct/class with methods? Use a hash map and a set? Write a unit test?" (yes / with docs / no)
- "Could you implement from memory: BFS on a grid? Dijkstra with a priority queue? Memoised recursion? Parsing with regex?" (yes / with docs / know the name only / never heard of it)
- "What do you want out of this AoC?" (pick one or two goals)
- "When stuck, do you prefer: a question back / a named technique / pseudocode / a code skeleton?"

Then **observe and correct**. The first one or two days act as a placement test.

### Updating the profile over time
Use a lightweight version of knowledge tracing:
- `learner/profile.md`: the dimensions above, edited by the agent and approved by the learner.
- `learner/concepts.md`: one row per concept, with state (`unseen | learning | known`), evidence (day, highest hint level used, date), and next review.
  - **Promote** to `known` after solving a puzzle that uses the concept unaided, at ≤L1, on two separate occasions.
  - **Demote** or keep at `learning` when L3 or higher was needed.
  - Use spaced re-exposure: when a later day uses a concept marked "learning", give *fewer* hints, which is adaptive fading.
- `learner/journal/dayNN.md`: a 3–5 line reflection after each day (what was new, what was hard, idiom learned). Prompting this builds metacognition, per LearnLM.
- The agent reads profile and concepts at session start, and writes updates at session end, *showing the diff* so the learner keeps control.

### How verbosity should scale with level
Use the expertise-reversal effect, applied separately per axis:

| | Algorithm novice | Algorithm expert |
|---|---|---|
| **Language novice** | Short chunks, one idea per turn. Worked generic examples. Explain *both* the concept and the syntax. Check understanding often. | Terse on the algorithm (just name it). Detailed on idioms, ownership/types and the standard library, with comparisons to their known language. |
| **Language expert** | Rich on the concept (why it works, complexity, a toy example). Terse on code. | Minimal: a one-line nudge or a technique name. No preamble, no recap, no explanation unless asked. |

General rules: one question per turn at L0–L1. Never bury the question at the end of a long block. Default length goes *down* as level goes up. "Too chatty" usually means explaining things the learner knows, so check `concepts.md`. "Too vague" usually means high-level hints given to a novice when they needed concrete code examples (Xiao et al.). The fix there is to move down a granularity level on Track B, not to give away Track A.

---

## 4. Advent of Code specifics

- **AI policy (current About page, verified 2026-11-28).** *"Should I use AI to solve Advent of Code puzzles? **No.** If you send a friend to the gym on your behalf, would you expect to get stronger? Advent of Code puzzles are designed to be interesting for humans to solve - no consideration is made for whether AI can or cannot solve a puzzle. If you want practice prompting an AI, there are almost certainly better exercises elsewhere"* ([adventofcode.com/2026/about](https://adventofcode.com/2026/about)).
  - Earlier years' wording only asked people not to use AI to get on the global leaderboard, that is, not to solve automatically until a day's leaderboard had filled ([2020 About, archived wording](https://adventofcode.com/2020/about); [Kotlin Slack discussion](https://slack-chats.kotlinlang.org/t/16004123/advent-of-code-s-new-ai-llm-policy-https-adventofcode-com-ab)).
  - **Implication:** the base must be a *tutor*. L5 is a last resort for learning, and the learner always writes or owns the code. Submitting AI-written answers is against the spirit of the event.
- **Getting unstuck is officially encouraged.** The About page suggests testing against the examples, building hand-checkable cases, asking a friend, or "ask for hints in the subreddit." Hints are explicitly normal. The agent is a hint-giver in that tradition.
- **2025 changes**, announced 22 Oct 2025 ([Wikipedia](https://en.wikipedia.org/wiki/Advent_of_Code); [r/adventofcode post](https://www.reddit.com/r/adventofcode/comments/1ocwh04/changes_to_advent_of_code_starting_this_december/)):
  - **12 puzzles** instead of 25, running Dec 1 to mid-December. The reason given is the creator's time: "building the puzzles accounts for the majority of that time".
  - **The global leaderboard was removed.** It was "one of the largest sources of stress for me, for the infrastructure, and for many users". Private leaderboards remain, and you can share a read-only view of one. "Please don't use this feature or data to create a 'new' global leaderboard."
  - Private leaderboards set their own rules on AI.
  - A 2026 event page exists (checked 2026-11-28). Design for 12 days, but don't hard-code the count.
- **No redistribution.** *"Advent of Code is free to use, not free to copy. If you're posting a code repository somewhere, please don't include parts of Advent of Code like the puzzle text or your inputs."* Solutions themselves are yours, and linking to puzzles is fine ([About](https://adventofcode.com/2026/about)). **Implications for the base:**
  - Keep `inputs/` and puzzle text in `.gitignore` (or a private submodule or an encrypted store).
  - Notes should paraphrase, not paste.
  - Tests should use the *example* values only in private, or the learner's own derived cases.
  - Before any push, the agent should warn if input or puzzle files are tracked.
- **Automation etiquette.** The page source asks: "Please be careful with automated requests; I'm not a massive company." The subreddit's automation FAQ asks tools to throttle, cache inputs (fetch once), and identify themselves; the operator is responsible for their tool's behaviour ([r/adventofcode automation wiki](https://www.reddit.com/r/adventofcode/wiki/faqs/automation), *(secondary; mirror summary)*). Fetch each input once with the session cookie, cache it locally, send a descriptive User-Agent, and never poll.
- **Community norms.** The 2025 discussion broadly backed Wastl's stance ([The New Stack](https://thenewstack.io/2025s-advent-of-code-event-chooses-tradition-over-ai/)), with a "learn, don't outsource" sentiment ([Remy Sharp](https://remysharp.com/2025/12/03/an-opportunity-to-learn-advent-of-code); [JetBrains "just enough AI"](https://blog.jetbrains.com/rust/2025/11/28/solving-advent-of-code-in-rust-with-just-enough-ai/)). Peter Norvig compared LLM solutions only *after* solving each day himself ([Norvig 2025 notebook](https://raw.githubusercontent.com/norvig/pytudes/main/ipynb/Advent-2025-AI.ipynb)). This is a good pattern for a "compare with AI after you solve" feature, as an optional review step: idiomatic refactor, performance, alternative approaches.

---

## 5. Concept taxonomy and map of AoC puzzles

Example days come from memory of the puzzles. The 2025 titles were verified against adventofcode.com. Use these as tags in `concepts.md` and as practice suggestions. Practising on *past* years is the safest way to target a weak concept.

| Concept | What to teach | Typical examples (year/day: title) |
|---|---|---|
| **Parsing / input shaping** | split/regex, multi-section input, column-wise parsing, numbers in text | 2024/3 Mull It Over (regex); 2022/5 Supply Stacks (columnar); 2025/6 Trash Compactor (column-wise); 2020/4 Passport Processing |
| **Recursive parsing / grammars / expression eval** | recursive descent, precedence, nested lists | 2022/13 Distress Signal; 2020/18 Operation Order; 2020/19 Monster Messages; 2021/18 Snailfish; 2021/16 Packet Decoder |
| **Grids (2D/3D, hex)** | coordinates, neighbors (4/8), bounds, complex numbers as coords, hex coords | 2024/4 Ceres Search; 2025/4 Printing Department; 2020/24 Lobby Layout (hex); 2017/11 Hex Ed; 2022/18 Boiling Boulders (3D) |
| **Flood fill / connected components** | BFS/DFS region labeling, perimeter vs sides | 2024/12 Garden Groups; 2021/9 Smoke Basin; 2022/18 (exterior surface) |
| **BFS shortest path** | unweighted grid/state BFS, multi-source | 2022/12 Hill Climbing; 2024/18 RAM Run; 2024/20 Race Condition; 2022/24 Blizzard Basin (time as state) |
| **DFS / backtracking / path enumeration** | visited sets, pruning | 2021/12 Passage Pathing; 2024/7 Bridge Repair; 2022/19 Not Enough Minerals (branch & bound); 2023/23 A Long Walk (longest path + graph compression) |
| **Dijkstra / A\*** | priority queue, state = (pos, dir, steps), all shortest paths | 2021/15 Chiton; 2023/17 Clumsy Crucible; 2024/16 Reindeer Maze; 2021/23 Amphipod (state-space) |
| **DP / memoization / counting** | top-down memo, counting instead of enumerating | 2023/12 Hot Springs; 2024/11 Plutonian Pebbles; 2024/19 Linen Layout; 2024/21 Keypad Conundrum; 2020/10 Adapter Array; 2021/21 Dirac Dice; 2025/7 Laboratories; 2025/11 Reactor (DAG path counting) |
| **Bucket counting (avoid materializing)** | count by key rather than simulate items | 2021/6 Lanternfish; 2021/14 Extended Polymerization |
| **Cycle detection** | hash state, find period, skip ahead | 2022/17 Pyroclastic Flow; 2023/14 Parabolic Reflector Dish; 2024/6 Guard Gallivant (loop check); 2020/8 Handheld Halting |
| **LCM of independent cycles** | per-component periods → LCM | 2023/8 Haunted Wasteland; 2023/20 Pulse Propagation; 2019/12 The N-Body Problem (per axis) |
| **Modular arithmetic / CRT** | mod reduction, CRT, modular inverse, modpow | 2020/13 Shuttle Search (CRT); 2022/11 Monkey in the Middle (mod product); 2019/22 Slam Shuffle (linear maps mod p); 2020/25 Combo Breaker; 2025/1 Secret Entrance (wraparound) |
| **Intervals / ranges** | merge, split, map ranges through transforms | 2023/5 If You Give A Seed A Fertilizer; 2023/19 Aplenty; 2022/15 Beacon Exclusion Zone; 2025/5 Cafeteria; 2021/22 Reactor Reboot (3D cuboids) |
| **Simulation / cellular automata** | careful step rules, double-buffering, infinite grids | 2020/17 Conway Cubes; 2022/23 Unstable Diffusion; 2021/11 Dumbo Octopus; 2021/20 Trench Map; 2018/15 Beverage Bandits |
| **Virtual machines / reverse engineering** | interpreter loop, then analyse the program | 2019 Intcode (days 2, 5, 7, 9, …); 2024/17 Chronospatial Computer; 2021/24 Arithmetic Logic Unit |
| **Bit manipulation** | masks, XOR, binary/octal digits, bitmask DP | 2021/3 Binary Diagnostic; 2020/14 Docking Data; 2024/22 Monkey Market; 2024/24 Crossed Wires (adder); 2022/16 Proboscidea Volcanium (bitmask DP); 2019/18 Many-Worlds (key bitmask) |
| **Graphs: topo sort, trees, union-find, cliques, cuts** | DAG ordering, tree from logs, DSU / Kruskal, max clique, min cut | 2024/5 Print Queue; 2019/14 Space Stoichiometry; 2022/7 No Space Left; 2025/8 Playground (DSU); 2024/23 LAN Party (cliques); 2023/25 Snowverload (min cut) |
| **Geometry: shoelace, Pick's, point-in-polygon** | polygon area from vertices, interior lattice points | 2023/10 Pipe Maze; 2023/18 Lavaduct Lagoon; 2025/9 Movie Theater (rectangles in polygon, coordinate compression) |
| **Linear algebra / equation solving** | 2×2 systems (Cramer), GF(2) systems, ILP/Z3, line intersections | 2024/13 Claw Contraption; 2023/24 Never Tell Me The Odds; 2025/10 Factory (XOR lights; integer linear system); 2022/21 Monkey Math (solve for unknown) |
| **Math patterns / extrapolation** | finite differences, polynomial fit, number-digit properties | 2023/9 Mirage Maintenance; 2023/21 Step Counter (quadratic extrapolation); 2025/2 Gift Shop (repeated digit patterns); 2022/25 Full of Hot Air (balanced base-5) |
| **Greedy** | local choice proofs | 2025/3 Lobby (pick max k digits) |
| **Linked lists / circular structures** | O(1) moves, index maps | 2020/23 Crab Cups; 2022/20 Grove Positioning System; 2018/9 Marble Mania |
| **Search + binary search on answer** | monotone predicate | 2024/18 RAM Run (Part 2); 2019/14 (Part 2) |
| **Hashing / custom sort keys** | tuple keys, comparators | 2023/7 Camel Cards; 2016/5 & 2015/4 (MD5) |
| **Spatial transforms / jigsaw** | rotations/reflections, 3D orientation, cube folding | 2020/20 Jurassic Jigsaw; 2021/19 Beacon Scanner; 2022/22 Monkey Map |
| **Packing / "read the input" tricks** | notice the actual input is easier than the general case | 2025/12 Christmas Tree Farm; 2023/21; 2023/8 (input structure enables LCM) |

**Meta-skills that recur, and that the tutor should teach explicitly:**
- Testing against the examples first.
- Estimating complexity before coding, especially for Part 2.
- Inspecting the *actual input* for structure the general problem lacks.
- Choosing a state representation.
- Visualising grids for debugging.

---

## Suggested artifacts for the base (from this research)
- `TUTOR.md` / output style: a **short** system prompt with the role, the two-track ladder, attempt-gating, and verbosity rules keyed to the profile.
- `learner/profile.md`, `learner/concepts.md`, `learner/journal/`: the learner model.
- Hooks: block writing a full solution unless L5 was confirmed, and block committing `inputs/**` or puzzle text.
- Commands such as `/hint`, `/hint L3`, `/scaffold`, `/explain`, `/solve` (confirm) and `/reflect`, so the learner pulls each level explicitly.
