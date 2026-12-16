# A case built to pass: stopped after the no-skill arm, because the scorer is wrong about one cell

16 December 2026. Task `xlsx-recover-data` at `c4fd665`. Solver: a Claude Haiku subagent. Skill, placebo and predictions were committed first, in `5c79577`.

**The case fails `trial.sensitive` on `valid`. The no-skill arm failed 5 runs of 5 on one cell, and in that cell the solver is right and the task's test file is wrong.** The placebo and skill arms were not run: a correct method gives the value the test rejects.

## The cell

The sheet "Growth Analysis" has a row "Avg Annual Budget ($M)" under the title "5-Year Growth Analysis (FY2019-2024)". The Science cell is missing.

| Column | Given in the workbook | Mean of FY2019 to FY2024 from the budget sheet |
|---|---|---|
| Aeronautics | 859.3 | 5,156 / 6 = 859.3 |
| Space Technology | 1100.2 | 6,601 / 6 = 1100.2 |
| Exploration | 6721.8 | 40,331 / 6 = 6721.8 |
| Science | missing | 45,662 / 6 = **7610.3** |

Every known cell in the row is the mean of the six years 2019 to 2024. By the same relation Science is 7610.3, which all five runs wrote. The test file expects 7444.4, which is the mean of the five years 2019 to 2023 (37,222 / 5). That reading contradicts the three columns above.

Each run passed the other 18 tests.

## Against `trial.sensitive`

| Part | Verdict | Why |
|---|---|---|
| `valid` | fail | the scorer fails an output that does the task as stated |
| `solvable` | fail | no arm can pass without writing a value the workbook contradicts |
| `scored`, `matched`, `uncontaminated`, `intelligent`, `open` | pass or as predicted | none of them saves the case |

## What it showed

1. **A no-skill failure is not yet room for a skill.** The screen picked this task because the solver failed it. The solver failed it because the scorer is wrong.
2. **Five identical failures are a warning.** When every run fails the same test with the same value, the cause sits in the task or the scorer more often than in the solver's judgment. The same pattern marked the sales task (one unstated rule) and the spreadsheet task (one mechanical step).
3. **The method in the skill is what found the fault.** Testing the relation on known cells settles which reading is right. The solvers had already done that without the skill, and said so in their reports.
4. **Reading the scorer after one screening failure would have saved the trial.** It cost four runs to learn what one look at the test file shows.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | `none` passes 1 or 2 runs of 5 | wrong: 0 |
| 2 | `placebo` within one run of `none` | not run |
| 3 | `skill` passes 4 or 5 runs of 5 | not run; a correct method cannot pass |
| 4 | The test file checks only values that follow from relations in the workbook | wrong: one of 15 does not |
| 5 | The case passes all seven parts | wrong: it fails `valid` and `solvable` |

## Next

- Before a trial, find out why the no-skill arm fails, and confirm the failure against the task's own data.
- A case whose scorer is right by construction needs tasks made here: a generator that builds each workbook from stated relations and keeps the answers.
