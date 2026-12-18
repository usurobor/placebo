# How we got here

The short account of how this repository reached its current shape, as of 18 December 2026, and the branches it cut on the way. Each trial's own plan says what it followed from; [trials/README.md](trials/README.md) lists them in order.

The first question, whether a skill improves a result, kept meeting the same wall: the model already succeeded without help ([property-framework](trials/property-framework/REPORT.md), [3d-scan-calc](trials/skillsbench-3d-scan-calc/REPORT.md), [own-cases](trials/own-cases/README.md), [run-it](trials/run-it/REPORT.md)), or the task or its scorer was at fault ([protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md), [own-case-relation-testing](trials/own-case-relation-testing/REPORT.md)). So the search turned to where the model fails ([self-prediction](trials/self-prediction/README.md)), and found that it fails at forecasting its own failures while rarely failing the tasks.

Three failures came out of that, each measured on fresh copies:

1. It is too gloomy about tasks it can do.
2. It fills the shape of the request against what it knows.
3. It makes an error it can name.

The repository was rebuilt around them on 18 December. A trial now stays when it shows a failure or tests a fix for one ([CRITERIA.md](CRITERIA.md)). The next steps are to repeat each failure on other tasks and models, and to check that each fix travels.

## Branches we cut

**The property framework.** Skills as lists of checkable properties, with a shared library and assessments. Dropped after the pilot found no guided arm beat none ([report](trials/property-framework/REPORT.md)). It continues as Cambium in another repository. Readable at [properties/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/properties), [skills/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/skills) and [assessments/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/assessments).

**The casebook of published studies.** Six studies read against one checklist (SkillCenter, Evaluating AGENTS.md, a two-agent ablation, reflective prompt optimization, a Popperian coding skill, profession prompts). Dropped in the pause review, which found that the loops that fed it were running the goal of 14 December ([review](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews/pause-2026-12-17.md)). The README keeps a citation to each paper. Readable at [cases/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/cases).

**The harvest and review loops.** Scheduled loops that pulled sources, reviewed and reported. Paused on 17 December. The review found that they maintained their own process, that the loop able to stop the others never ran, and that the queue asked about plumbing ([review](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews/pause-2026-12-17.md)). Readable at [ops/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/ops), [sources/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/sources), [reviews/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews) and [QUEUE.md](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/QUEUE.md).

**The redesign casebook.** Public cases where a project replaced its own design. The review records that all three cases were of a kind its own README excludes from the completeness count ([review](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews/pause-2026-12-17.md)). Readable at [redesigns/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/redesigns).

**Promptfoo plumbing.** A compile step and scorer that ran property tests through Promptfoo. The reason for dropping it was not recorded; it served only the property framework. Readable at [trials/score_run.py](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/score_run.py).

**Planned trials that never ran.** Four plans moved to [INBOX.md](INBOX.md): [cases-additive](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/cases-additive), [genre-question](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/genre-question), [forecast-gpt](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/forecast-gpt) and [own-tasks-count-first](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/own-tasks-count-first). The last was replaced by own-tasks-reask before any run ([plan](trials/own-tasks-reask/PLAN.md)). The other three were never run; the files record no reason they stopped.
