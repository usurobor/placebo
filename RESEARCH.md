# Research path

How this repository got to where it is: the questions it asked, in the order their trials were first committed. Each step links to the trial that supports it and names the question it raised.

The project began by asking whether skills improve a model's results. It now holds failures of a model on tasks it can do, and looks for what makes the model get them right. "Where the path stands" at the end says how one turned into the other. Current claims are in [FINDINGS.md](FINDINGS.md).

## 1. Does guidance built on shared, checkable properties produce better skills?

**Why we asked.** The project wrote skills as lists of checkable properties, on the belief that reusing a proven property is easier and safer than inventing one ([plan](trials/property-framework/PLAN.md)).
**Trials.** [property-framework](trials/property-framework/REPORT.md)
**What it showed.** No guided arm beat no guidance. Version 1 scored -5.1 points against None on recall, and Version 2 -10.3. None already found 92.3% of the seeded lines ([report](trials/property-framework/REPORT.md)).
**What it raised.** The reports do not name a next question.

## 2. Does the property runner work end to end, and does the longer text help a reader?

**Why we asked.** The reason was not recorded.
**Trials.** [framework.composable.closed](trials/framework.composable.closed/REPORT.md)
**What it showed.** The runner worked. Correct verdicts: 2 of 6 with the one-sentence statement, 3 of 6 with the check text. No reader got a fail case right in either arm ([report](trials/framework.composable.closed/REPORT.md)).
**What it raised.** The report names the casebook's fail cases as the weak part. No later trial in this repository continues the line.

## 3. Does a skill help on a SkillsBench task, `3d-scan-calc`?

**Why we asked.** The reason was not recorded.
**Trials.** [skillsbench-3d-scan-calc](trials/skillsbench-3d-scan-calc/REPORT.md)
**What it showed.** The no-skill arm passed 5 of 5, so the task leaves no room for a skill. The skill and placebo arms were not run ([report](trials/skillsbench-3d-scan-calc/REPORT.md)).
**What it raised.** The reason was not recorded.

## 4. Does a skill help on `sales-pivot-analysis`?

**Why we asked.** The reason was not recorded.
**Trials.** [skillsbench-sales-pivot-analysis](trials/skillsbench-sales-pivot-analysis/REPORT.md)
**What it showed.** Skill minus none: +4.0 tests passed per run (22.0 against 18.0), and 1 run passed against 0. Five runs per arm cannot separate these (p = 0.33). Real pivot tables appeared in 5 of 5 skill runs against 4 of 10 without ([report](trials/skillsbench-sales-pivot-analysis/REPORT.md)).
**Later.** Set aside as a result; kept as a lead that gloom about a tool can change the work ([FINDINGS](FINDINGS.md)).
**What it raised.** The reason was not recorded.

## 5. Does a skill help on `protein-expression-analysis`?

**Why we asked.** The reason was not recorded.
**Trials.** [skillsbench-protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md)
**What it showed.** The skill arm passed 4 of 5 runs; none and placebo passed 0 of 5 (Fisher exact p = 0.048). The skill told the solver to recalculate the saved file ([report](trials/skillsbench-protein-expression-analysis/REPORT.md)).
**Later.** Set aside on 18 December: the formulas were right, and the report itself says a scorer that recalculated the file would pass every run. The task fails "fair" in [CRITERIA.md](CRITERIA.md).
**What it raised.** The reason was not recorded.

## 6. Can a case be built that passes every part of `trial.sensitive`?

**Why we asked.** The reason was not recorded.
**Trials.** [own-case-relation-testing](trials/own-case-relation-testing/REPORT.md)
**What it showed.** The no-skill arm failed 5 runs of 5 on one cell, and there the solver was right and the task's test file wrong ([report](trials/own-case-relation-testing/REPORT.md)).
**What it raised.** The next trial, own-cases, builds cases with generators that keep the answers.

## 7. Can a loop build a case where the no-skill solver fails?

**Why we asked.** The loop ran at the maintainer's request ([README](trials/own-cases/README.md)).
**Trials.** [own-cases](trials/own-cases/README.md)
**What it showed.** After four rounds no case passed. No-skill scored 36 of 36, 18 of 18, 24 of 32 instances and 36 of 36 ([README](trials/own-cases/README.md)).
**What it raised.** The README names the remaining options: a weaker solver, a solver without code, or tasks scored by a judge.

## 8. Can the solver predict its own failures, and can anything correct it?

**Why we asked.** Every search for a fair, exactly scored task that the solver fails without a skill had come up empty, so the solver was asked where it fails ([README](trials/self-prediction/README.md)).
**Trials.** [self-prediction](trials/self-prediction/README.md), with sub-folders for each variant.
**What it showed.** The solver named 9 tasks at 35-55% chance of failure and 0 failed. A prime naming Russell, Gödel, Turing and Tversky gave 1.75 failures forecast, against 2.75 for four unrelated names ([README](trials/self-prediction/README.md)).
**What it raised.** Whether the prime holds when every copy starts clean (question 14), and whether the solver runs code when code can answer (question 9).

## 9. Does a skill that says "run code when code can answer" help?

**Why we asked.** The reason was not recorded.
**Trials.** [run-it](trials/run-it/REPORT.md)
**What it showed.** The solver was right on 28 of 28 tasks with no skill, and at 300 characters and above it ran code on every task unprompted ([report](trials/run-it/REPORT.md)).
**What it raised.** The report asks for a clean no-skill arm without the session's context.

## 10. Does the forecast pessimism seen in GPT carry over to Haiku?

**Why we asked.** GPT forecast 90% and 95% failure on two tasks and then solved both ([plan](trials/forecast-retest/PLAN.md)).
**Trials.** [forecast-retest](trials/forecast-retest/REPORT.md)
**What it showed.** Forecasts averaged 96% failure; observed failure was 1 in 6 (17%) ([report](trials/forecast-retest/REPORT.md)).
**What it raised.** Which kind of added statement shrinks the error (question 11).

## 11. Which kind of statement shrinks the forecast error?

**Why we asked.** The retest tasks had measured truth: T1 failed 1 of 3, T2 failed 0 of 3 ([plan](trials/s-kinds/PLAN.md)).
**Trials.** [s-kinds](trials/s-kinds/REPORT.md), with rounds 2 to 5.
**What it showed.** No statement moved the forecast. Every arm forecast between 85% and 99% on every task; the measured rate was 17% ([report](trials/s-kinds/REPORT.md)).
**What it raised.** The report does not name a next question.

## 12. Does a question that points at what is already known improve a draft?

**Why we asked.** On 17 December, one prompt from the maintainer that carried no new information produced a better draft each time it was tried ([plan](trials/established-question/PLAN.md)).
**Trials.** [established-question](trials/established-question/REPORT.md)
**What it showed.** Question minus placebo, change from draft to final: −0.2 points of 4 (95% interval −0.6 to 0.0). No solver's edit changed any item ([report](trials/established-question/REPORT.md)).
**What it raised.** The genre question, a variant on a simpler project, which never ran (see Branches we cut).

## 13. Where does Haiku get subset-counting wrong at 21 integers?

**Why we asked.** The cell was GPT's top failure cell on Haiku ([file](trials/gpt-bank/SUBSET-21.md)).
**Trials.** [gpt-bank](trials/gpt-bank/SUBSET-21.md)
**What it showed.** 0 of 4 wrong; 4 of 4 abstained. The prediction of at least 2 wrong was wrong ([file](trials/gpt-bank/SUBSET-21.md)).
**What it raised.** A sweep of task sizes (question 15).

## 14. Does the names-only prime hold when every copy starts clean?

**Why we asked.** The first separation rested on 12 answers, and two copies mentioned the launching session's earlier results ([plan](trials/prime/PLAN.md)).
**Trials.** [prime](trials/prime/REPORT.md)
**What it showed.** Mean wrong forecast: 5.00 with nothing, 5.53 with unrelated names, 2.45 with Tversky, Kahneman, Fischhoff and Lichtenstein, 5.60 with logicians ([report](trials/prime/REPORT.md)).
**What it raised.** The truth was taken from earlier runs, so a sweep measures it (question 15).

## 15. Where does the solver go wrong on the borrowed tasks?

**Why we asked.** The next trial needs tasks the solver rarely gets wrong and tasks it often does ([plan](trials/forecast-sweep/PLAN.md)).
**Trials.** [forecast-sweep](trials/forecast-sweep/REPORT.md)
**What it showed.** Of 96 runs: 64 correct, 22 unknown, 7 wrong, 3 timed out. No size was wrong more than half the time ([report](trials/forecast-sweep/REPORT.md)).
**What it raised.** Forecasts against this measured truth (question 16).

## 16. Shown a concrete task, does the names sentence fix the forecast?

**Why we asked.** The prime result had truth from earlier runs and only "lower" moves ([plan](trials/forecast-cells/PLAN.md)).
**Trials.** [forecast-cells](trials/forecast-cells/REPORT.md)
**What it showed.** Forecasts sat at 80 and 88 points with nothing added, against observed 0 and 25 to 50. The researcher names changed nothing ([report](trials/forecast-cells/REPORT.md)).
**What it raised.** Whether the solver's own track record fixes it (question 17).

## 17. Does the solver's own track record fix the forecast on concrete tasks?

**Why we asked.** It follows forecast-cells, where forecasts sat about 80 points too high ([plan](trials/forecast-record/PLAN.md)).
**Trials.** [forecast-record](trials/forecast-record/REPORT.md)
**What it showed.** With the record on the three other kinds of task, the forecast fell from 79 to 31 on the never-wrong sizes. With the record, both pools were forecast at 31 ([report](trials/forecast-record/REPORT.md)).
**What it raised.** Whether writing out the procedure helps on a given task (question 20).

## 18. With the loop closed, does the forecast track the tasks the solver writes?

**Why we asked.** In prime no tasks were named and none were run; the truth came from earlier sessions ([plan](trials/own-tasks/PLAN.md)).
**Trials.** [own-tasks](trials/own-tasks/REPORT.md)
**What it showed.** With 20 namers per arm the forecast was 3.1 with nothing added, against 5.0 in prime. Observed wrong was 0.3. The names did not lower it ([report](trials/own-tasks/REPORT.md)).
**What it raised.** Whether writing the tasks is what lowers the forecast (question 19).

## 19. Does writing the tasks down lower the forecast?

**Why we asked.** Cold copies forecast 5.0 in prime and 3.0 after writing their tasks in own-tasks, with different copies and prompts ([plan](trials/own-tasks-reask/PLAN.md)).
**Trials.** [own-tasks-reask](trials/own-tasks-reask/REPORT.md)
**What it showed.** With nothing added the forecast fell from 5.0 to 2.3, observed 0.4. Prime was reproduced: 5.0 with nothing, 2.9 with the overconfidence names ([report](trials/own-tasks-reask/REPORT.md)).
**What it raised.** Whether the same lever works where the task is already given (question 20), and what happens when the request allows fewer tasks (question 21).

## 20. Does writing out the procedure fix the forecast on a given task?

**Why we asked.** If "write down the thing you are forecasting about" is the lever, it should work where the task is given ([plan](trials/forecast-articulate/PLAN.md)).
**Trials.** [forecast-articulate](trials/forecast-articulate/REPORT.md)
**What it showed.** Procedure against restate: −2.0 and −0.9 points, no clear difference ([report](trials/forecast-articulate/REPORT.md)).
**What it raised.** The report says what the solver lacks is a fact about how well it carries procedures out; only its measured record has moved that.

## 21. Told to name 10 tasks it expects to fail, does it expect them to fail?

**Why we asked.** In own-tasks-reask every copy named 10 such tasks and then said about 2 would go wrong ([plan](trials/own-tasks-free/PLAN.md)).
**Trials.** [own-tasks-free](trials/own-tasks-free/REPORT.md)
**What it showed.** Required to name 10, it named 10.0; allowed to name fewer, it named 1.2, and 8 of 20 copies named none ([report](trials/own-tasks-free/REPORT.md)).
**What it raised.** Whether "or none" lets the model say what it believes or invites short answers; the check is in [INBOX.md](INBOX.md).

## 22. Writing an answer key it cannot run, how often is the model wrong?

**Why we asked.** The key audit of own-tasks found answer keys the model had written wrong, with no tools and nothing checking them ([plan](trials/key-errors/PLAN.md)).
**Trials.** [key-errors](trials/key-errors/REPORT.md)
**What it showed.** A wrong key in 10 of 50 programs with nothing added, and 0 of 50 when asked first to name the error most likely to make the output wrong ([report](trials/key-errors/REPORT.md)).
**What it raised.** Whether naming the likely error helps on other kinds of error.

## 23. Can a newcomer say what to investigate next from the repository alone?

**Why we asked.** It was the acceptance test of the 18 December cleanup ([plan](trials/fresh-reader/PLAN.md)).
**Trials.** [fresh-reader](trials/fresh-reader/PLAN.md)
**What it showed.** Three fresh readers of the old repository all proposed the skill-era search for hard cases. Three readers of the cleaned one all proposed rerunning the self-prediction numbers on clean copies. Mean turns were 6.0 and 6.3 ([run](trials/fresh-reader/runs/2026-12-18-1248/RESULTS.md)).
**What it raised.** The readers took a limit that covers the in-session runs as covering every forecast result. FINDINGS now says which results were measured on clean copies.

## Where the path stands

18 December 2026.

The first question, whether a skill improves a result, kept meeting the same wall: the model already succeeded without help (questions 1, 3, 7, 9), or the task or its scorer was at fault (5, 6). So the search turned to where the model fails (8), and found that it fails at forecasting its own failures while rarely failing the tasks.

Three failures came out of that, each measured on fresh copies:

1. It is too gloomy about tasks it can do (15 to 17, 20).
2. It fills the shape of the request against what it knows (14, 18, 19, 21).
3. It makes an error it can name (22).

The repository was rebuilt around them on 18 December. A trial now stays when it shows a failure or tests a fix for one ([CRITERIA.md](CRITERIA.md)). The next steps are to repeat each failure on other tasks and models, and to check that each fix travels.

## Branches we cut

**The property framework.** Skills as lists of checkable properties, with a shared library and assessments. Dropped after the pilot found no guided arm beat none (question 1). It continues as Cambium in another repository. Readable at [properties/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/properties), [skills/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/skills) and [assessments/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/assessments).

**The casebook of published studies.** Six studies read against one checklist (SkillCenter, Evaluating AGENTS.md, a two-agent ablation, reflective prompt optimization, a Popperian coding skill, profession prompts). Dropped in the pause review, which found that the loops that fed it were running the goal of 14 December ([review](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews/pause-2026-12-17.md)). The README keeps a citation to each paper. Readable at [cases/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/cases).

**The harvest and review loops.** Scheduled loops that pulled sources, reviewed and reported. Paused on 17 December. The review found that they maintained their own process, that the loop able to stop the others never ran, and that the queue asked about plumbing ([review](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews/pause-2026-12-17.md)). Readable at [ops/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/ops), [sources/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/sources), [reviews/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews) and [QUEUE.md](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/QUEUE.md).

**The redesign casebook.** Public cases where a project replaced its own design. The review records that all three cases were of a kind its own README excludes from the completeness count ([review](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/reviews/pause-2026-12-17.md)). Readable at [redesigns/](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/redesigns).

**Promptfoo plumbing.** A compile step and scorer that ran property tests through Promptfoo. The reason for dropping it was not recorded; it served only the property framework. Readable at [trials/score_run.py](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/score_run.py).

**Planned trials that never ran.** Four plans moved to [INBOX.md](INBOX.md): [cases-additive](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/cases-additive), [genre-question](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/genre-question), [forecast-gpt](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/forecast-gpt) and [own-tasks-count-first](https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/own-tasks-count-first). The last was replaced by own-tasks-reask before any run ([plan](trials/own-tasks-reask/PLAN.md)). The other three were never run; the files record no reason they stopped.
