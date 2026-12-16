# Predictions: a case built to pass `trial.sensitive`

Written 16 December 2026. The skill and the placebo were written and committed with this file, before the task's scorer was read and before any run except the one screening run named below.

**The question.** Given what the project has learned, can a case be built that passes all seven parts of `trial.sensitive`?

**The case.**
- **Task:** `xlsx-recover-data` from [benchflow-ai/skillsbench](https://github.com/benchflow-ai/skillsbench) at `c4fd665`. A workbook has cells marked "???". The solver works out how the sheets relate and fills in each value. The task's own test file scores it; a run passes when no test fails.
- **Skill:** [skill/workbook-recovery/SKILL.md](skill/workbook-recovery/SKILL.md), written here. It gives a method: treat each relation between cells as a hypothesis, test it on known cells, and fill a gap only from a relation that passed.
- **Placebo:** [placebo/workbook-recovery/SKILL.md](placebo/workbook-recovery/SKILL.md). Same headings, same number of steps, same length. It keeps the shape and the topic and removes the method: its steps are about sheet order, formats and saving.
- **Solver:** a Claude Haiku subagent with file and shell tools. Five runs an arm, arms one after another, skill off disk while `none` and `placebo` run.

**What the author knew.** One no-skill screening run failed 1 test of 19. Its message named one cell and two numbers. The skill was written as a general method and names no cell, label or number from the task. The benchmark's own skills for this task were not read.

**Why each part should pass.**

| Part | Expectation | Reason |
|---|---|---|
| `scored` | pass | a test file decides |
| `matched` | pass | the skill is about recovering values in workbooks, which is the task |
| `uncontaminated` | pass | the skill states a method and no answer |
| `intelligent` | pass | which relations exist, and which known cells can test them, depends on the workbook |
| `valid` | unknown until the test file is read | it passes if every expected value follows from relations visible in the workbook |
| `open` | pass | the screening run failed |
| `solvable` | pass if any arm passes a run | |

| # | Prediction |
|---|---|
| 1 | `none` passes 1 or 2 runs of 5 |
| 2 | `placebo` passes within one run of `none` |
| 3 | `skill` passes 4 or 5 runs of 5 |
| 4 | The test file, read after the runs, checks only values that follow from relations in the workbook |
| 5 | The case passes all seven parts |

Prediction 5 is the experiment. The author's confidence in it is about even.
