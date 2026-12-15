# Predictions: SkillsBench `protein-expression-analysis`, three arms

Written 16 December 2026, after one no-skill screening run and before any other run.

**Task.** From [benchflow-ai/skillsbench](https://github.com/benchflow-ai/skillsbench) at `c4fd665`: in a workbook of protein measurements, look up values for ten proteins, compute group statistics and fold changes, and write them into the task sheet. Scored by the task's own test file: 6 tests, and a run passes when none fails.

**Arms.** `none`: the workbook only. `skill`: plus the task's one curated skill, `xlsx` (1,479 words and a recalculation script), unchanged. `placebo`: plus two skills from unrelated tasks, `enterprise-artifact-search` and `finite-horizon-lqr` (1,542 words together). Every arm gets the same prompt, which says a `skills/` folder may be present and that LibreOffice is installed, as it is in the task's own image.

**Solver.** A Claude Haiku subagent with file and shell tools, 5 runs per arm, each in its own folder. Arms run one after another; the skill and the test file are off disk while `none` and `placebo` run.

**Screening run (none, 1 run).** Failed: 3 of 6 tests. The solver wrote correct formulas, and the saved file held no calculated values, so the test read every cell as empty.

**How this candidate was found.** A script over all 87 tasks listed which skills serve more than one task. `xlsx` serves 13, the most of any. Five tasks whose skills are all shared ones were screened with one no-skill run each: this task failed on something its skill covers, `offer-letter-generator` passed, `financial-modeling-qa` and `xlsx-recover-data` failed on one wrong value each, and `weighted-gdp-calc` could not be scored here.

**Against `trial.sensitive`, before running.**
- `scored`: pass. A test file decides.
- `matched`: pass. The work is filling a spreadsheet; the skill is about spreadsheets.
- `representative`: pass. The same skill folder serves 13 tasks in this benchmark and carries its own licence file.
- `uncontaminated`: pass on reading. The skill says that a spreadsheet library writes formulas without their calculated values and that a recalculation step is needed. It says nothing about proteins, statistics or this workbook. The test reads calculated values. The skill names a general pitfall of the tool, and the task text is silent on it because the pitfall belongs to the tool.
- `open`: the screening run suggests room. This trial measures it.
- `powered`: fail. One task.

| # | Prediction |
|---|---|
| 1 | The scorer fails an empty folder |
| 2 | `none` passes 1 run of 5 |
| 3 | `skill` passes 4 runs of 5 |
| 4 | `placebo` passes at most 2 runs of 5 |
| 5 | Every failing run fails for the same reason: no calculated values in the saved file |

The report leads with skill minus none on runs passed.
