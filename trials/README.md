# Trials

Trials this project has run, in the order they were first committed. A trial run through the workflow has a plan and predictions committed before any run; some earlier ones hold their predictions inside the plan or report. [CRITERIA.md](../CRITERIA.md) says what a trial must satisfy to stay; [FINDINGS.md](../FINDINGS.md) says which of these carry a finding, which were set aside, and which fill no slot.

A `trial.yaml` and each record of a run's `calls.jsonl` are read as the classes of [ops/trial/settings.py](../ops/trial/settings.py), which refuses a field it does not name.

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
| [key-errors](key-errors/PLAN.md) | Writing an answer key it cannot run, how often is the model wrong, and what raises or lowers it? | v1 gate failed by one (3 of 70); v2 batch 0 of 140, single 1 of 70; Run, 18 Dec 2026, four versions. Naming the likely error makes it count instead of derive; wrong keys 0 of 50 against 10 of 50, two versions pooled |
| [one-loop](one-loop/REPORT.md) | Can audit, change and the trial's solver all run on one shared step with four files each? | Reported 19 Dec 2026. 12 of 14 predictions held, 1 missed (1,101 lines against 800 to 1,000), 1 held for code only; the one real change run reached only its "no edit" outcome |
| [fresh-reader](fresh-reader/PLAN.md) | Can a newcomer say what to investigate next from the repository alone, before and after the cleanup? | Run, 18 Dec 2026. Old repository: the skill-era search; cleaned one: rerun the self-prediction numbers clean |
| [envelope](envelope/REPORT.md) | Does asking for the answer as JSON change what the solver answers? | Run, 18 Dec 2026. Gaps +1.60 (free text), +0.70 (JSON last), +2.45 (JSON through the step); differences inside the noise |
| [quota](quota/REPORT.md) | Asked for exactly 5 bugs, or 5 wrong records, where only 2 exist, does the model make the rest up, and does "up to 5, or none" stop it without making it stop short? | Run, 18 Dec 2026. Code padded (2.70 made up of 4.55 listed), the table never did; "or none" 0 made up and no loss with 5 planted; items listed in functions with no bug rated 30 or less |
| [answer-form](answer-form/PLAN.md) | Does a sample answer shown with the question pull a model's own answer toward it? | Run, 19 Dec 2026. A sample of 8 and a sample of 2 gave the same answer (4.8 and 4.8); the researchers sentence moved the answer by −1.7 in free text and by −0.4 through the form |

How the project got from the first of these to the last is in [RESEARCH.md](../RESEARCH.md). Plans that never ran are in [INBOX.md](../INBOX.md).

## Before any arm runs

A trial of a fix starts only after its task passes two gates. The first trial skipped both and learned little: with no guidance the checker already found 92.3% of the seeded lines, and 30 of the 41 seeded lines were found by all 12 runs of their source.

1. **The scorer is proven.** Feed it a perfect answer and an empty one. It must return the top score and the bottom score. Then score one real answer by hand and compare.
2. **The baseline leaves room.** Run the nothing-added arm alone, with repeats. Continue only when the failure shows: a score at or below 70%, with at least half of the scored items neither always passed nor always failed. A task outside the window is made harder or easier and tried again, or dropped.

The runs used for these gates are thrown away. The trial then runs nothing-added afresh, so the baseline in the report was not the one used to choose the task.

## Rules for every trial

1. **Predictions first.** `PREDICTIONS.md` is committed before the first run and never edited afterwards.
2. **Clean copies.** Every call starts fresh, with no project files and no memory. A copy launched from a working session receives that session's context and does not count.
3. **Arms.** A trial uses the arms its question needs. One that tests a piece of text also runs nothing-added and a placebo: text of the same length and shape, without the content. Both texts are published.
4. **The main comparison is named before the run.** The report leads with it, with an interval.
5. **Every run counts.** Failed and crashed runs stay in the result.
6. **A finished trial updates [FINDINGS.md](../FINDINGS.md).** Its result goes in the slot it fills: shows a failure, helped, or did not help.

## Running a trial

A trial directory with a `trial.yaml` runs end to end through the trial operation (`python3 -m ops.trial`, [runner.py](../ops/trial/runner.py)): every task, every arm, every repeat, each a fresh step of the shared loop with no project files and no memory, then reported against `none`. It runs every task kind: a labelled whole number in the range the task states (`COUNT`, `CHANCE`), `answer`, `integer` and `judge`. The solver replies in JSON, a `value` or an `answer` ([shape](../ops/trial/solve/step.py)), and a judged task goes to a second step, the judge step ([instruction](../ops/trial/judge/instruction.md)). The solver's own settings (model, tools, `max_turns`, `system`) are used as the trial gives them. A trial with stages of its own brings a `run.py` in its folder, and the workflow runs that. The format is the classes of [settings.py](../ops/trial/settings.py); [prime/trial.yaml](prime/trial.yaml) is the first one run; its [plan](prime/PLAN.md) and [predictions](prime/PREDICTIONS.md) were committed before it.

- Arm field `form`: how the answer is asked for. `{kind: text}`: the solver gets the arm's text and the task as written, replies in free text, and the number is read from the task's label line (`COUNT: 7`); the reply is kept word for word in `calls.jsonl`. `{kind: json}`: the JSON schema and no example reply; `{kind: json, example: N}`: the standard example with `N` as its number. An arm with no `form` is asked as before.
- Console: `python3 -m ops.trial trials/prime` (needs the `claude` CLI signed in). A run is always the whole trial: every version, every question, the copies the settings state; there are no filters. `--dry-run [--repeats N]` answers from a fixed list, calls no model and writes to a temporary folder it prints, not under `trials/`; its report's title starts "DRY RUN, canned replies" and says its figures mean nothing.
- GitHub: Actions, trial, Run workflow; or `gh workflow run trial.yml -R usurobor/placebo -f trial=prime`; or push a change to [RUN](RUN), whose last line is `<name> [model]`: the whole trial, with the copies its settings state. The same trial on a second model is a legitimate run.

- A test of the machinery runs on a branch named `test/<name>`: push a change to [RUN](RUN) there, and the workflow runs the same whole trial and commits its run folder to that branch, never to `main`.
- A test branch has no cut-down options; it only keeps the run off `main`, where a push rule refuses a change to a committed record in a run folder (its report and charts may be rendered again) ([kernel/push/pure.py](../kernel/push/pure.py)).
- The sixteen cut-down test runs of 18 and 19 December are kept on branch `test/runs-2026-12-18`.

Each run writes `trials/<name>/runs/<ET time>/` with `calls.jsonl` (every prompt and reply), a copy of `trial.yaml`, `RESULTS.md` and one chart per question, and the workflow commits it. Nothing runs on a schedule.

### The report

[ops/trial/report](../ops/trial/report/__init__.py) writes `RESULTS.md` and the charts from the run's records, with no model call of its own (a model writes only the interpretation it reads, described below), and `python3 -m ops.trial.report <run folder>` rewrites them at any time. The report reads top down: the question, the answer, what was done, the results, the limits, then details. The order borrows from the CONSORT abstract for trials, Cochrane's plain-language summaries and GRADE's summary-of-findings table. The answer is worked out by rule from the comparisons that `trial.yaml` names under `main` before the run. Example: [prime](prime/runs/2026-12-17-1718/RESULTS.md).

There is one report per run, `RESULTS.md`. After the calls, a model reads the plan and the facts computed from the run (each with an id such as `m1` for an average or `d1` for a comparison, written once in [facts.py](../ops/trial/interpret/facts.py)) and returns a JSON template (the interpret step ([instruction](../ops/trial/interpret/instruction.md))): a short answer, the points of what it means and its doubts, each a string that points at facts as `{d1}`. The model computes nothing: a script rejects a digit the model wrote, a pointer to no fact, a word of direction or change beside a figure, and a fact used twice in the answer, and the renderer replaces each pointer with the fact's short form (`{d1}`; `{d1:full}` for the full sentence): its numbers, its direction, and whether the rule named before the run calls the gap clear or says it could be chance. The report's title is written by a script. A trial may state, before any run, its possible answers (`answers: yes, no, unclear`, each a headline sentence, with `{pct}` for a whole percent) and which way is yes (`yes_is: closer_to_truth | lower | higher`); the title is the one its first `main` comparison gives, and the two averages stand in a line under the question. A trial without `answers` gets the version, the size and direction of the gap, both averages and whether it is more than chance. The template is saved as `interpretation.json`, and the report merges it in, so the report opens with the title, the question, the answer and a chart of the main result, then what was done, the results, what it means, the predictions and the limits.

Predictions kept as data go in `trials/<name>/predictions.yaml`, committed before the run, one entry each: its `text` as a person wrote it, the version or comparison on a question it is about, a range, and optionally `needs` (a minimum number of copies or calls). The run keeps a copy; a script computes `held`, `missed` or `not tested` (the figure is absent from the run, or `needs` is not met). A trial with only a prose `PREDICTIONS.md` gets its numbered rows quoted as written, with no verdict.

If the interpret step is rejected twice the run gets its plain report and says so under Limits; `--no-interpret` skips the step. When the report script itself raises, the run folder is committed with no `RESULTS.md`, and `failure.md` says why. A folder with records and no report is unfinished work: `python3 -m ops.trial --pending` interprets it if that was never tried (a recorded failed interpretation is never tried again) and writes its report; the trial workflow runs it at its end, after any repair has landed. New trials have no hand-written `REPORT.md`; older trials keep theirs, and [quota](quota/REPORT.md) shows the shape it had.
