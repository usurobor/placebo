# Round 2: finding an unstated rule on a grid

Written 16 December 2026, before any solver run.

**Area and why.** Round 1 showed that this solver follows a process that is stated in full. Here the rule is not stated. Each task shows three before-and-after pairs of a grid world and asks for the next step of a fourth grid. The solver has to find which cells count as neighbours and how the edges behave. A solver that assumes the familiar rule, or checks a guess on part of an example, gets the wrong grid.

**The case.**
- **Tasks:** sets of 6 from [gen.py](gen.py). The generator keeps a task only when all 1,280 candidate rules that fit the three pairs give the same fourth grid, so the answer is forced by the examples.
- **Scorer:** [score.py](score.py), exact match of the grid. A run's score is the share of tasks right.
- **Skill:** [skill/rule-finding/SKILL.md](skill/rule-finding/SKILL.md): list the open choices, test every candidate against every example in full, answer only from survivors.
- **Placebo:** [placebo/rule-finding/SKILL.md](placebo/rule-finding/SKILL.md): same headings, steps and length; about writing the answer file.
- **Solver:** a Claude Haiku subagent with file and shell tools.

**Read first.** Two independent Sonnet readers solved a practice set (seed 11) and a fresh set (seed 12) with their own programs. They matched the generator on 12 tasks of 12 and found one surviving rule in each task.

**Then.** Three no-skill runs on the practice set; above 70% the case has no room. Otherwise three arms on the fresh set, five runs each.

| # | Prediction |
|---|---|
| 1 | `none` scores between 20% and 70% on the practice set |
| 2 | Its wrong grids come from a rule that fits only part of the examples |
| 3 | If the arms run: `skill` scores at least 25 points above `none`; `placebo` within 10 points of `none` |

The author's confidence that this round ends in a pass is about one in three.

## Result

`none` scored 6 of 6 on the practice set in all three runs. Each run wrote a program that tried candidate rules against the examples. The case has no room: it fails `open` at the ceiling. The arms were not run.

| # | Prediction | Result |
|---|---|---|
| 1 | `none` scores between 20% and 70% | wrong: 100% |
| 2 | Wrong grids come from a partly fitting rule | no wrong grids |
| 3 | Arms | not run |

**Learned.** When the task text names what is left open, this solver enumerates the candidates in code without being told. The skill's method is what the solver already does. Two rounds now show the same thing: a search over a stated space leaves no room. The next round uses a task with no feedback on quality, where the solver has to decide for itself whether its answer is good enough.
