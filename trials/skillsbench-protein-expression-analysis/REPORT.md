# SkillsBench `protein-expression-analysis`: the skill arm passes 4 of 5, the other arms 0 of 5

16 December 2026. Task at `c4fd665`. Solver: a Claude Haiku subagent with file and shell tools. Scored by the task's own test file (6 tests); a run passes when none fails. Predictions were committed first, in `36887ff`.

**Skill minus none: +80 points on runs passed (4 of 5 against 0 of 5; Fisher exact, two-sided p = 0.048). The placebo arm matches none at 0 of 5.**

| Arm | Runs passed | Tests passed per run | Tokens per run |
|---|---|---|---|
| none | 0 of 5 | 3, 3, 3, 3, 3 | 84,253 |
| placebo | 0 of 5 | 3, 3, 3, 3, 3 | 83,811 |
| skill | 4 of 5 | 6, 3, 6, 6, 6 | 90,615 |

Skill against all ten runs without it: 4 of 5 against 0 of 10 (p = 0.004). The two tests are not independent and nothing is corrected for making two comparisons. Rows are in [runs/table.csv](runs/table.csv).

## What it showed

1. **All eleven failures have one cause.** Every failing run wrote correct formulas with a spreadsheet library and saved the file without calculated values. The test reads calculated values and finds every cell empty.
2. **The solvers knew.** Most failing runs reported that the file holds no cached values and would calculate when opened. Several recalculated a scratch copy to check their numbers, then delivered the uncalculated file.
3. **The skill changes that one decision.** It says a file written this way holds formulas without values, calls recalculation mandatory, and ships a script that does it. Four skill runs ran the script on the file they delivered. The fifth recalculated a scratch copy and delivered the original, as the no-skill runs did.
4. **The placebo did nothing.** Two unrelated skills of the same total length left the result at 0 of 5, so the effect belongs to the skill's content.
5. **The skill arm cost about 8% more tokens per run.**

## Against `trial.sensitive`

| Part | Verdict | Why |
|---|---|---|
| `scored` | pass | the task's test file decides |
| `matched` | pass | spreadsheet work, spreadsheet skill |
| `representative` | pass | the same skill folder serves 13 of the benchmark's 87 tasks and carries its own licence file |
| `uncontaminated` | pass | the skill names a general pitfall of the library; it says nothing about proteins, statistics or this workbook |
| `open` | fail as written | none passes 0 of 5, below the 30% lower bound |
| `powered` | fail | one task |

The trial did what the property exists for: it separated a skill from no skill and from a placebo. Two parts still fail as worded. `open` has a lower bound that excludes a task the solver always fails and the skill fixes. `powered` describes a set of tasks, and the other five parts describe one task with one skill and one solver. Both are the maintainer's to change.

## Limits

- **One task, five runs an arm.** The result says this skill helps this solver on this task.
- **The outcome hinges on the benchmark's choice to read calculated values.** A scorer that recalculated the file itself would pass every arm. The task's own image has LibreOffice installed, as this folder does.
- **Arms ran one after another**, none, then placebo, then skill.
- **Solvers are subagents of a working session.** Some reported seeing notes from that session and ignored them.
- **The skill ships a script.** The gain comes from the skill saying the step is needed and from the script that performs it. This trial does not separate the two.
- The 15 output files stay out of the repository; the table holds a hash of each.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | The scorer fails an empty folder | held |
| 2 | `none` passes 1 run of 5 | wrong: 0 |
| 3 | `skill` passes 4 runs of 5 | held |
| 4 | `placebo` passes at most 2 runs of 5 | held: 0 |
| 5 | Every failing run fails for the same reason | held: all 11 |

## How the candidate was found

A script over the 87 tasks counted how many tasks each skill serves. `xlsx` serves 13 and `pdf` 11. Five tasks whose skills are all shared ones got one no-skill run each:

| Task | Result | Note |
|---|---|---|
| `protein-expression-analysis` | fail | no calculated values; this trial |
| `offer-letter-generator` | pass | 18 of 18 tests |
| `financial-modeling-qa` | fail | answer 24, expected 23 |
| `xlsx-recover-data` | fail | 18 of 19 tests, one value wrong |
| `weighted-gdp-calc` | not scored | its test needs a converter that is not installed here |

## Next

- Repeat on the other tasks that use the same `xlsx` skill and write formulas, to see whether the effect holds across tasks.
- Split the skill: its text without the script, and the script without the text.
