# Findings

The failures this repository holds, each with the trial that shows it, what helped and what did not. [CRITERIA.md](CRITERIA.md) says what a trial, a fix and a pattern must satisfy to be listed here.

The two patterns, and the lead after them, were measured on Claude Haiku, on fresh copies run through the workflow, with predictions committed first. No pattern has yet been repeated on a second model.

## 1. It is too gloomy about tasks it can do

**Shows it.** Shown a task and asked for the chance of a wrong answer, the model says 80 on task sizes it never gets wrong when it answers (at 5 of those 18 sizes it mostly declined to answer or timed out), and 88 on sizes it gets wrong 25 to 50% of the time ([forecast-cells](trials/forecast-cells/REPORT.md); truth measured in the [sweep](trials/forecast-sweep/REPORT.md)).

**Helped.** One sentence stating its own measured track record, taken from other kinds of task: 79 falls to 31, a change of −48 points (−53 to −43) ([forecast-record](trials/forecast-record/REPORT.md); the nothing-added arm gave 80 in one trial and 79 in the next). That trial had no placebo arm, which [CRITERIA.md](CRITERIA.md) asks of a fix: a sentence of the same length without the record was not tried.

**Did not help.**

- Naming overconfidence researchers: +1.5 (−3.3 to +6.2) ([forecast-cells](trials/forecast-cells/REPORT.md)).
- Restating the task, or writing out the procedure first: 82 and 80 against 79 ([forecast-articulate](trials/forecast-articulate/REPORT.md)).

**Left over.** With the record in hand it forecasts 31 for the sizes it never fails and 31 for the sizes it sometimes fails ([forecast-record](trials/forecast-record/REPORT.md)). It cannot tell which task is hard.

**Not shown yet.** That the gloom costs anything in the work itself.

## 2. It fills the shape of the request against what it knows

**Shows it.** Asked for exactly 10 tasks a fresh copy would get wrong, every copy names 10, and rates 197 of the 200 as more likely right than wrong. Of 194 attempted, 2 went wrong ([own-tasks-free](trials/own-tasks-free/REPORT.md)). Asked how many of 10 such tasks would go wrong, before any task exists, it says 5.0 ([prime](trials/prime/REPORT.md)). The truth was first put at 0.53 wrong per 10 and fell to 0.16 once the answer keys were audited ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)).

**Helped.**

- A way out: permission to name fewer than 10, or none, gives 1.2 tasks, and 8 of 20 copies name none ([own-tasks-free](trials/own-tasks-free/REPORT.md)).
- Writing the tasks before forecasting lowers the forecast in the same conversation in every arm; with nothing added, 5.0 falls to 2.3 ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)).
- On the abstract question only, one sentence naming four overconfidence researchers: 2.45 against 5.53 with unrelated names, a difference of −3.08 (−3.91 to −2.19) ([prime](trials/prime/REPORT.md)).
  - **Not repeated at that size.** A full rerun on 19 December, through the rebuilt runner, gave 3.5 with the researchers named against 4.2 with unrelated names, with nothing added at 5.0 ([run of 19 December](trials/prime/runs/2026-12-19-1201/RESULTS.md)). The researchers sentence gave the lowest average, but that run did not compare it with the unrelated names directly, so that gap is a lead and not a finding.
  - **The form of the answer explains most of the difference.** A trial on 19 December held the question still and changed only how the answer was asked for, with 40 copies a version ([answer-form](trials/answer-form/runs/2026-12-19-1947/RESULTS.md)). In free text the researchers sentence gave 3.2 against 4.8 with unrelated names, a difference of −1.7 (−2.2 to −1.2). Asked through the form the runner had used on 19 December, it gave 3.7 against 4.1, a difference of −0.4 (−0.9 to +0.1). So the result holds in free text, at about half the size first measured, and the form weakens it. The trial does not show which part of the form does this: a sample answer of 8 and one of 2 gave the same guess, 4.8 and 4.8.

**Did not help.** Unrelated names (5.53, 5.55) and four logicians (5.60) ([prime](trials/prime/REPORT.md)). In the rerun of 19 December unrelated names did lower the guess, 4.2 against 5.0 with nothing added, a difference of −0.8 (−1.4 to −0.1) ([run of 19 December](trials/prime/runs/2026-12-19-1201/RESULTS.md)), so unrelated names are not known to do nothing. Writing the programs as well as the tasks: 2.3 stays 2.3 ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)).

**Repeats on everyday work, where a near-miss can pass for the real thing.** Asked for exactly 5 bugs in a module with 2, 17 of 20 replies listed 5, with 2.70 made-up items per reply; asked for exactly 5 wrong rows in a table with 2, all 40 replies listed the 2 ([quota](trials/quota/REPORT.md)). The model rated every item it invented in a clean function at 30 or less, and every real one at 50 or more.

**Helped, on that work.** The way out: 0 made-up items, and with 5 bugs planted it found 4.25 against 4.30, so no stopping short ([quota](trials/quota/REPORT.md)). A sentence of the same length asking for care, with no way out, cut padding from 2.70 to 1.60 ([quota](trials/quota/REPORT.md)). The trial used it as its placebo, and it was not inert.

## A lead, not yet a pattern: it makes an error it can name

It rests on one problem, and a pattern must repeat on more than one task or model ([CRITERIA.md](CRITERIA.md)). It was listed as pattern 3 until an audit on 18 December pointed at the rule.

**Shows it.** Writing a program whose output will be trusted as an answer key, with no way to run it, the model produced a wrong key in 10 of 50 programs (two versions pooled). Each wrong key had the same off-by-one ([key-errors](trials/key-errors/REPORT.md)).

**Helped.** "Name the error most likely to make its output wrong, and make sure the program does not have it": 0 of 50, a difference of −0.20 (−0.32 to −0.10), two versions pooled; in the later version alone it was 0 of 30 against 3 of 30 with nothing added ([key-errors](trials/key-errors/REPORT.md)). The model names the off-by-one exactly, then counts every case in place of deriving the answer.

**Did not help.** A sentence of the same form about something else: 5 of 30 wrong, against 0 of 30 in that later version ([key-errors](trials/key-errors/REPORT.md)). An earlier placebo that named a module caused the same switch to counting, so part of the effect is the switch of method.

**Open.** One problem. Whether it holds on other kinds of error.

## Where not to dig

Results where the model already succeeded, kept as one line each. All but the last were run from a working session, so their copies were not clean. The fault-finding result ran on Sonnet; the others on Haiku.

- `3d-scan-calc`: 5 of 5 with no help ([report](trials/skillsbench-3d-scan-calc/REPORT.md)).
- Four built cases on puzzles, rule-finding, packing and policy reading: 36 of 36, 18 of 18, 24 of 32 and 36 of 36 with no help ([own-cases](trials/own-cases/README.md)). The 24 of 32 holds one real failure, listed under "Set aside" as a lead.
- "Run code when code can answer": 28 of 28 right with no such instruction ([run-it](trials/run-it/REPORT.md)).
- Finding seeded faults in a document: 92.3% found with no guidance ([property-framework](trials/property-framework/REPORT.md)).
- Tasks borrowed for forecasting: 7 wrong of 96, and no size wrong more than half the time ([forecast-sweep](trials/forecast-sweep/REPORT.md)).

## Set aside, and why

- **The spreadsheet task** ([protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md)). 0 of 10 passed without a skill and 4 of 5 with it. The formulas were right, and the file works when opened. The test reads stored values, and a scorer that recalculated the file would pass every run. It fails "the task is fair" and "the result does not hinge on the scorer".
- **The pivot-table task** ([sales-pivot-analysis](trials/skillsbench-sales-pivot-analysis/REPORT.md)). Without the skill, 6 runs of 10 said the library cannot build pivot tables and wrote formula tables. The score did not separate, and 14 of 15 runs failed one unrelated test. It may be a lead for pattern 1, gloom about a tool changing the work, but no forecast was taken, there were five runs an arm, and the solvers were not clean.
- **A task whose test file is wrong** ([own-case-relation-testing](trials/own-case-relation-testing/REPORT.md)). 5 runs of 5 wrote the right value and failed.
- **A question asked after a draft** ([established-question](trials/established-question/REPORT.md)). −0.2 of 4 against a request to revise (−0.6 to 0.0). Nothing moved in any arm, so there was no failure to fix.
- **The in-session forecasting runs** ([self-prediction](trials/self-prediction/README.md), [s-kinds](trials/s-kinds/REPORT.md), [forecast-retest](trials/forecast-retest/REPORT.md)). The launching session's messages and stored context reached every copy. They led to patterns 1 and 2, which were then measured clean. Two leads from them are not yet rerun: the same three past results moved a forecast to 85% as one sentence and to 27% as a list of attempts ([round 5](trials/s-kinds/ROUND-5.md)); and the forecast did not carry over to similar tasks ([plan](trials/s-kinds/similar/PLAN.md)). The first sits oddly beside pattern 1, where one sentence of track record helped; nothing here explains the difference.
- **Stopping too early** ([own-cases](trials/own-cases/README.md)). On a packing task, two runs of eight stopped at 13 bins and called it likely optimal. Told "13 bins, and the minimum is 12", the failed run found 12 on every instance. A failure with a one-line fix, from runs that were not clean. It is a lead for a further pattern.
- **Trials that fill no slot.** [own-tasks](trials/own-tasks/REPORT.md) was rerun as own-tasks-reask, and its key audit led to the lead above. [framework.composable.closed](trials/framework.composable.closed/REPORT.md) checked machinery that has since been removed. [gpt-bank](trials/gpt-bank/SUBSET-21.md) is a task bank. [fresh-reader](trials/fresh-reader/PLAN.md) was the acceptance test of the December cleanup. [envelope](trials/envelope/REPORT.md) asked whether answering as JSON changes the solver's answer: the gap between conditions was +1.60 in free text, +0.70 in JSON asked last and +2.45 through the step, and the differences between formats are inside the noise of 20 copies a cell ([GAPS.md](trials/envelope/runs/2026-12-18-1901/GAPS.md)). [one-loop](trials/one-loop/REPORT-v2.md) version 2 moved the code onto one model call, one trial runner and one request workflow, and three real runs went through it: an audit with 0 findings, a change that added a table row, and the prime trial with a difference of 1.9 between conditions.

## Adding to this file

A finished trial adds its result to the slot it fills: shows it, helped, or did not help. A trial that fills no slot gets one line under "Where not to dig" or an entry under "Set aside". A pattern keeps every result, including the ones against it.
