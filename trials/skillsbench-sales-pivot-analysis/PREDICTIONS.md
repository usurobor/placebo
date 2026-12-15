# Predictions: SkillsBench `sales-pivot-analysis`, three arms

Written 16 December 2026, after one no-skill screening run and before any other run.

**Task.** From [benchflow-ai/skillsbench](https://github.com/benchflow-ai/skillsbench) at `c4fd665`: read population data from a PDF and income data from a spreadsheet, and build an Excel report with four pivot tables and an enriched source sheet. Scored by the task's own test file: 26 tests, and a run passes when none fails.

**Arms.** `none`: the two input files. `skill`: plus the task's two curated skills, `pdf` (788 words) and `xlsx` (975 words), unchanged. `placebo`: plus two skills from unrelated tasks, `azure-bgp` and `excitation-signal-design` (1,772 words together). Every arm gets the same prompt, which says a `skills/` folder may be present.

**Solver.** A Claude Haiku subagent with file and shell tools, 5 runs per arm, each in its own folder. Arms run one after another; the skill and the test file are off disk while `none` and `placebo` run.

**Screening run (none, 1 run).** Failed: 12 tests passed, 11 failed, 3 skipped. The solver built formula tables and reported that its library cannot create real pivot tables. One further failure came from a state value the test rejects.

**Against `trial.sensitive`, before running.**
- `scored`: pass. A test file decides.
- `matched`: pass. The skills cover reading PDFs and writing spreadsheets, which is the work.
- `representative`: pass on reading. Both are general-purpose skills; neither names this task's data.
- `uncontaminated`: pass on reading. A search of both skills for the task's field names (state, population, earners, income, quartile) finds only one generic example that puts "Quarter" on columns. The `xlsx` skill teaches how to build a pivot table; it does not say which tables this task wants.
- `open`: the screening run suggests room. This trial measures it.
- `powered`: fail. One task.

| # | Prediction |
|---|---|
| 1 | The scorer fails an empty folder |
| 2 | `none` passes 0 runs of 5 |
| 3 | `skill` passes 2 runs of 5, and passes more tests per run than `none` in every run |
| 4 | `placebo` passes 0 runs of 5 and its tests passed per run stay within 2 of `none` |
| 5 | Every `skill` run builds real pivot tables; no `none` or `placebo` run does |

The report leads with skill minus none on tests passed per run, then runs passed.
