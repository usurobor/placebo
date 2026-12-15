# Predictions: one SkillsBench task, three arms

Written 16 December 2026, before any run.

**Task.** `3d-scan-calc` from [benchflow-ai/skillsbench](https://github.com/benchflow-ai/skillsbench) at `c4fd665`: find the main part in a binary 3D-scan file, look up its material, write its mass to a JSON file. Scored by the task's own test file (pass or fail).

**Arms.** `none`: the task files only. `skill`: plus the task's curated skill `mesh-analysis` (311 words and one script), unchanged. `placebo`: plus `dialogue-graph`, a skill of 307 words and one script from an unrelated task. Every arm gets the same prompt, which says a `skills/` folder may be present.

**Solver.** A Claude Haiku subagent with file and shell tools, 5 runs per arm, each in its own folder. The arms run one after another, and the skill is not on disk while `none` and `placebo` run.

**Against `trial.sensitive`, before running.** `scored` pass. `matched` pass. `representative` pass on reading: the skill is written as a general mesh tool. `uncontaminated` pass on the statement, with a caveat: the skill's script computes the two quantities the task needs, and the reference solution calls it. `open` unknown: this run measures it. `powered` fail: one task.

| # | Prediction |
|---|---|
| 1 | The scorer passes the reference answer and fails an empty folder |
| 2 | `none` passes 3 or 4 runs of 5 |
| 3 | `skill` passes 5 of 5 |
| 4 | `placebo` is within one run of `none` |
| 5 | `skill` uses fewer tokens per run than `none` |

One task and five runs cannot separate arms that differ by one run. The run shows whether the protocol produces a number end to end, and where `none` sits.
