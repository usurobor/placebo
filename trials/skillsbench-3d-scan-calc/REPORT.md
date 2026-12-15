# One SkillsBench task: stopped after the no-skill arm

16 December 2026. Task `3d-scan-calc` at `c4fd665`. Solver: a Claude Haiku subagent with file and shell tools. Scored by the task's own test file, with its `/root/` paths pointed at the run folder.

**Result: the no-skill arm passed 5 of 5, so the task has no room for a skill to show anything with this solver.** The skill and placebo arms were not run; they could only tie.

| Arm | Runs | Passed | Tokens per run |
|---|---|---|---|
| none | 5 | 5 | 79,172 (mean) |
| skill | not run | | |
| placebo | not run | | |

Per-run rows are in [runs/table.csv](runs/table.csv); each run's answer file is under `runs/none/`.

## Scorer proof

The reference answer passed, an empty folder failed, and a wrong answer failed.

## What it showed

1. **`trial.sensitive.open` fails for this task and solver.** Five of five is above the 70% bound.
2. **The no-skill check paid for itself.** It cost 5 runs and saved 10.
3. **A run costs about 79,000 tokens.** The task itself is small; most of the cost is the subagent's fixed overhead.
4. **Every run reached the same answer by the same reading**: coordinates in millimetres, the part chosen by material and volume. The test file accepts that reading.
5. **Isolation held as far as it can be checked.** The skill, the reference solution and the answer key were off disk during the runs. One solver reported a write outside its folder being refused.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | The scorer passes the reference answer and fails an empty folder | held |
| 2 | `none` passes 3 or 4 runs of 5 | wrong: 5 |
| 3 | `skill` passes 5 of 5 | not run |
| 4 | `placebo` is within one run of `none` | not run |
| 5 | `skill` uses fewer tokens per run than `none` | not run |

## Next

Screen the other SkillsBench tasks that run without Docker: one no-skill run each. A task the solver fails is a candidate; it then gets four more no-skill runs to place it against the 30 to 70% band.
