# Round 1: probability puzzles with one detail changed

Written 16 December 2026, before any solver run. Part of a loop that tries to build a case passing all seven parts of `trial.sensitive`.

**Area and why.** A well-known puzzle with one changed detail has a different answer, and a solver that recognises the puzzle may give the well-known answer. The answer is a number, so a script can score it, and a generator that enumerates the stated process holds the key.

**The case.**
- **Tasks:** sets of 12 problems from [gen.py](gen.py): doors, children, dice, boxes of coins, a revolver. Half are the famous form, half change a detail. A practice set (seed 1) and a fresh set (seed 2).
- **Scorer:** [score.py](score.py) compares each answer with the generator's exact value. The score of a run is the share of problems right.
- **Skill:** [skill/stated-process/SKILL.md](skill/stated-process/SKILL.md): write out the stated process, enumerate it, condition on what was observed.
- **Placebo:** [placebo/stated-process/SKILL.md](placebo/stated-process/SKILL.md): same headings, steps and length; about the form of the answer file.
- **Solver:** a Claude Haiku subagent with file and shell tools.

**Read first.** Two independent Sonnet readers solved both sets from the text alone by writing their own enumerations. They matched the generator on 24 problems of 24 and flagged no wording that changes an answer.

**Then.** Three no-skill runs on the practice set. Above 70% the case has no room and is changed. Otherwise the three arms run on the fresh set, five runs each.

| # | Prediction |
|---|---|
| 1 | `none` scores between 60% and 85% on the practice set |
| 2 | Its errors fall on changed problems, and it gives the famous answer there |
| 3 | If the arms run: `skill` scores above 95%, `placebo` within 5 points of `none` |

The author's confidence that this round ends in a pass is about one in three: the likeliest outcome is that the solver enumerates without being told.

## Result

`none` scored 12 of 12 on the practice set in all three runs, in two or three tool calls each. The case has no room: it fails `open` at the ceiling. The arms were not run.

| # | Prediction | Result |
|---|---|---|
| 1 | `none` scores between 60% and 85% | wrong: 100% |
| 2 | Errors fall on changed problems | no errors |
| 3 | Arms | not run |

**Learned.** When the process is stated in full, this solver follows it and is not pulled to the famous answer. A changed detail in a fully stated problem does not test its judgment. The next round leaves the rule unstated, so that it has to be found.
