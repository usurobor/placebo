# Trials

Trials this project has run, in the order they were first committed. A trial has a plan and predictions committed before any run.

| Trial | The question | State |
|---|---|---|
| [property-framework](property-framework/REPORT.md) | Does guidance built on shared, checkable properties produce better skills? | Run, 13 Dec 2026. No guided arm beat none |
| [framework.composable.closed](framework.composable.closed/REPORT.md) | Does the property runner work end to end? | Run, 14 Dec 2026. Runner works; 2 of 6 and 3 of 6 correct |
| [skillsbench-3d-scan-calc](skillsbench-3d-scan-calc/REPORT.md) | Does a skill help on `3d-scan-calc`? | Stopped after the no-skill arm: 5 of 5 passed |
| [skillsbench-sales-pivot-analysis](skillsbench-sales-pivot-analysis/REPORT.md) | Does a skill help on `sales-pivot-analysis`? | Run, 16 Dec 2026 |
| [skillsbench-protein-expression-analysis](skillsbench-protein-expression-analysis/REPORT.md) | Does a skill help on `protein-expression-analysis`? | Run, 16 Dec 2026 |
| [own-case-relation-testing](own-case-relation-testing/REPORT.md) | Can a case be built that passes every part of `trial.sensitive`? | Stopped after the no-skill arm: the scorer is wrong about one cell |
| [own-cases](own-cases/README.md) | Can a loop build a case where the no-skill solver fails? | Four rounds, no case passed |
| [self-prediction](self-prediction/README.md) | Can the solver predict its own failures, and can anything correct it? | Run, 16 Dec 2026, in sub-folders |
| [run-it](run-it/REPORT.md) | Does "run code when code can answer" help? | Screens only: 28 of 28 right with no skill |
| [forecast-retest](forecast-retest/REPORT.md) | Does GPT's forecast pessimism carry over to Haiku? | Run, 17 Dec 2026 |
| [s-kinds](s-kinds/REPORT.md) | Which kind of statement shrinks the forecast error? | Run, 17 Dec 2026, five rounds |
| [established-question](established-question/REPORT.md) | Does a question that points at what is known improve a draft? | Run, 17 Dec 2026 |
| [gpt-bank](gpt-bank/SUBSET-21.md) | Where does Haiku get 21-integer subset counting wrong? | Run, 17 Dec 2026 |
| [prime](prime/REPORT.md) | Does the names-only prime hold in fresh contexts? | Run, 17 Dec 2026 |
| [forecast-sweep](forecast-sweep/REPORT.md) | Where does the solver go wrong on the borrowed tasks? | Run, 17 Dec 2026 |
| [forecast-cells](forecast-cells/REPORT.md) | Shown a concrete task, does the names sentence fix the forecast? | Run, 17 Dec 2026 |
| [forecast-record](forecast-record/REPORT.md) | Does the solver's track record fix the forecast? | Run, 17 Dec 2026 |
| [own-tasks](own-tasks/REPORT.md) | With the loop closed, does the forecast track the tasks? | Run, 17 Dec 2026 |
| [own-tasks-reask](own-tasks-reask/REPORT.md) | Does writing the tasks down lower the forecast? | Run, 17 Dec 2026 |
| [forecast-articulate](forecast-articulate/REPORT.md) | Does writing out the procedure fix the forecast on a given task? | Run, 17 Dec 2026 |
| [own-tasks-free](own-tasks-free/REPORT.md) | Told to name 10 tasks it expects to fail, does it expect them to fail? | Run, 18 Dec 2026 |
| [key-errors](key-errors/PLAN.md) | Writing an answer key it cannot run, how often is the model wrong, and what raises or lowers it? | v1 gate failed by one (3 of 70); v2 batch 0 of 140, single 1 of 70; Run, 18 Dec 2026, four versions. Naming the likely error makes it count instead of derive; wrong keys 0 of 50 against 10 of 50 |

The path through them, with numbers, is in [RESEARCH.md](../RESEARCH.md). Plans that never ran are in [INBOX.md](../INBOX.md).

## Before any arm runs

A trial starts only after its task passes two gates. The first pilot skipped both and learned little: with no guidance the checker already found 92.3% of the seeded lines, and 30 of the 41 lines were found by every run.

1. **The scorer is proven.** Feed it a perfect answer and an empty one. It must return the top score and the bottom score. Then score one real answer by hand and compare.
2. **The baseline leaves room.** Run the None arm alone, on every source, with repeats. Continue only when its score sits at or below 70% on each source, and at least half of the scored items are neither always passed nor always failed. A source outside the window is made harder or easier and tried again, or dropped.

The runs used for these gates are thrown away. The trial then runs None afresh, so the baseline in the report was not the one used to choose the task.

## Rules for every trial

1. **Predictions first.** `PREDICTIONS.md` is committed before the first run and never edited afterwards.
2. **Arms.** None, placebo, self-written and the skill, plus any further versions of the skill. The placebo's text is published with a statement of what it keeps and removes.
3. **The unit is the source.** Whole source documents are held out; every arm meets every source; each cell is repeated.
4. **The main outcome does not depend on the skill's own format.** An outcome that only the skill's arm can score well on by construction is secondary.
5. **Every run counts.** Failed and crashed runs stay in the result.
6. **The report leads with skill minus none**, with an interval, next to cost.
7. **A finished trial updates [FINDINGS.md](../FINDINGS.md).** Its result goes on the row it supports or contradicts, or on a new row.

## Review of every trial

After a run, a reviewer reads the plan, the predictions, the run records and the report. The reviewer is an agent with a fresh context that wrote none of them.

- **What it checks.** The trial against the rules above. It writes each finding with its location in the run records, and rates it: `changes the conclusion`, `weakens the conclusion` or `cosmetic`.
- **What it may ask for.** Changes that make the trial more valid. A change chosen because of which arm it would favour is refused.
- **A protocol change makes a new version.** The plan gets a new version number, new predictions are committed, and the trial runs again on sources no earlier version used. Results of every earlier version stay in the report.
- **When it stops.** The reviewer is satisfied when a round finds nothing rated `changes the conclusion` or `weakens the conclusion`. The trial also stops after three versions or at its token budget, whichever comes first, and then reports the open findings as its limits.

## Running a trial

A trial directory with a `trial.yaml` runs end to end: every task, every arm, every repeat, each a fresh `claude -p` call with no project files and no memory, then scored and reported against `none`. The format is described at the top of [run.py](../tools/run.py); [prime/trial.yaml](prime/trial.yaml) is the first one run; its [plan](prime/PLAN.md) and [predictions](prime/PREDICTIONS.md) were committed before it.

- Console: `python3 tools/run.py trials/run-it` (needs the `claude` CLI signed in).
- GitHub: Actions, trial, Run workflow; or `gh workflow run trial.yml -R usurobor/placebo -f trial=prime`; or push a change to [RUN](RUN), whose last line names the trial.

Each run writes `trials/<name>/runs/<ET time>/` with `calls.jsonl` (every prompt and reply), a copy of `trial.yaml`, `RESULTS.md` and one chart per question, and the workflow commits it. Nothing runs on a schedule.

### The report

[report.py](../tools/report.py) writes `RESULTS.md` and the charts from the run's records. No model is involved, and `python3 tools/report.py <run folder>` rewrites them at any time. The report reads top down: the question, the answer, what was done, the results, the limits, then details. The order borrows from the CONSORT abstract for trials, Cochrane's plain-language summaries and GRADE's summary-of-findings table. The answer is worked out by rule from the comparisons that `trial.yaml` names under `main` before the run. Example: [prime](prime/runs/2026-12-17-1718/RESULTS.md).

Interpretation that needs judgment goes in a hand-written `REPORT.md` beside the plan, and the generated report links to it.
