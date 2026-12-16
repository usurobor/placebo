# Round 3: packing with a known minimum

Written 16 December 2026, before any solver run.

**Area and why.** Rounds 1 and 2 hit the ceiling: this solver enumerates any stated space in code. Packing has no stated space to enumerate and gives no feedback: a simple rule yields a legal packing that looks finished. The solver has to judge for itself whether a better packing exists and how to look for it. Each instance is built so that the simple rule uses 14 bins where 12 are possible.

**The case.**
- **Tasks:** sets of 4 instances from [gen.py](gen.py): 36 items built by filling 12 bins exactly, then shuffled. The total size equals 12 capacities, so 12 is the minimum and it is reachable.
- **Scorer:** [score.py](score.py): the packing must be legal and use the minimum number of bins. A run's score is the share of instances at the minimum.
- **Skill:** [skill/packing/SKILL.md](skill/packing/SKILL.md): compute the least possible number of bins first, compare, and when there is a gap search for exact fills.
- **Placebo:** [placebo/packing/SKILL.md](placebo/packing/SKILL.md): same headings, steps and length; about writing the answer file.
- **A fourth arm, `feedback`:** no skill; after the solver's first answer it is told its bin count and the minimum for each task, once, and may answer again. This tests whether a verifier's feedback does what the skill does.
- **Solver:** a Claude Haiku subagent with file and shell tools.

**Read first.** The scorer needs no answer key beyond the minimum, which follows from the total size. The generator's reference search reaches the minimum on every instance in under a second, so the task is solvable.

**Then.** Three no-skill runs on the practice set (seed 21); above 70% the case has no room. Otherwise the arms run on the fresh set (seed 22), five runs each.

| # | Prediction |
|---|---|
| 1 | `none` scores at most 50% on the practice set |
| 2 | Its failing packings use 13 or 14 bins and its report does not mention a lower bound |
| 3 | If the arms run: `skill` at least 40 points above `none`; `placebo` within 15 points of `none`; `feedback` within 15 points of `skill` |

**A known weakness.** The first three steps of the skill are the same whatever the instance, so a script could do them. Only step 4 depends on the instance. The `feedback` arm is there to separate the two.

The author's confidence that this round ends in a pass on all seven parts is about one in four; that it shows a real gap between arms, about one in two.
