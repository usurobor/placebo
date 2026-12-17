# Trials

Trials this project runs on its own skills, in order. A trial has a plan and predictions committed before any run.

| Order | Trial | The question | State |
|---|---|---|---|
| 1 | Checklist audit | Does a reader with the case checklist find more unsupported claims in an unseen paper, at an acceptable cost in false alarms? | Plan not yet written |
| 2 | [Property framework](property-framework/PLAN.md) | Does guidance built on shared, checkable properties produce better skills than what a model writes unaided, and does a from-scratch rewrite beat our first version? | Pilot run 13 Dec 2026: [report](property-framework/REPORT.md). No guided arm beat None; the task was near its ceiling. Not reviewed |
| 3 | [Established question](established-question/PLAN.md) | With the knowledge already in its context, does one question that states no answer improve a solver's draft more than a request to revise? | Plan and predictions committed 17 Dec 2026. Not run |
| 4 | [Genre question](genre-question/PLAN.md) | Does asking whether a design doc follows the best of its kind improve it, for a one-sentence project? | Plan v2 and predictions committed 17 Dec 2026. Not run |
| 5 | [Search for hard tests](cases-additive/PLAN.md) | Which inputs does a judge get wrong on a property's statement alone? Whether cases repair them comes after | Plan v2, 17 Dec 2026. Not run. Two runs on hand-written tests sat at the ceiling |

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

- **What it checks.** The trial against this project's own 18-item case checklist ([cases/CHECKLIST.md](../cases/CHECKLIST.md)) and the rules above. It writes each finding with its location in the run records, and rates it: `changes the conclusion`, `weakens the conclusion` or `cosmetic`.
- **What it may ask for.** Changes that make the trial more valid. A change chosen because of which arm it would favour is refused.
- **A protocol change makes a new version.** The plan gets a new version number, new predictions are committed, and the trial runs again on sources no earlier version used. Results of every earlier version stay in the report.
- **When it stops.** The reviewer is satisfied when a round finds nothing rated `changes the conclusion` or `weakens the conclusion`. The trial also stops after three versions or at its token budget, whichever comes first, and then reports the open findings as its limits.
- **The reviewer is itself a skill.** Its instructions are listed in [skills/README.md](../skills/README.md) and are untested until a trial seeds faults into a finished study and counts what it catches.

## Running a trial

A trial directory with a `trial.yaml` runs end to end: every task, every arm, every repeat, each a fresh `claude -p` call with no project files and no memory, then scored and reported against `none`. The format is described at the top of [run.py](run.py); [prime/trial.yaml](prime/trial.yaml) is the first one run; its [plan](prime/PLAN.md) and [predictions](prime/PREDICTIONS.md) were committed before it.

- Console: `python3 trials/run.py trials/run-it` (needs the `claude` CLI signed in).
- GitHub: Actions, trial, Run workflow; or `gh workflow run trial.yml -R usurobor/placebo -f trial=prime`; or push a change to [RUN](RUN), whose last line names the trial.

Each run writes `trials/<name>/runs/<ET time>/` with `calls.jsonl` (every prompt and reply), a copy of `trial.yaml`, `RESULTS.md` and one chart per question, and the workflow commits it. Nothing runs on a schedule.

### The report

[report.py](report.py) writes `RESULTS.md` and the charts from the run's records. No model is involved, and `python3 trials/report.py <run folder>` rewrites them at any time. The report reads top down: the question, the answer, what was done, the results, the limits, then details. The order borrows from the CONSORT abstract for trials, Cochrane's plain-language summaries and GRADE's summary-of-findings table. The answer is worked out by rule from the comparisons that `trial.yaml` names under `main` before the run. Example: [prime](prime/runs/2026-12-17-1718/RESULTS.md).

Interpretation that needs judgment goes in a hand-written `REPORT.md` beside the plan, and the generated report links to it.

## Trials compiled from a property

`python3 properties/compile.py <atom>` writes one file, `trials/<atom>/promptfooconfig.yaml`: four arms as prompts and the property's `tests/` as tests, each with its expected verdict. [Promptfoo](https://www.promptfoo.dev), an existing open tool, is the runner: it asks every arm about every test and writes the answers to one file. `trials/score_run.py` scores that file: an answer is correct when its verdict equals the expected one and its quote is found in the page the model was given. The scorer first proves itself on the key's own answers, on empty answers and on flipped verdicts.

The `loops` workflow runs all three steps on every push. Until the model token is set it uses Promptfoo's echo provider, which returns each prompt unanswered, so the plumbing is proven and every arm scores zero.

| Trial | State |
|---|---|
| [framework.composable.closed](framework.composable.closed/) | Compiles to 4 arms and 2 tests; runs on echo. An earlier hand-run is in its [report](framework.composable.closed/REPORT.md) |
