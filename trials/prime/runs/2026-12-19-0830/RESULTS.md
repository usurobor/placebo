# Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer: The comparisons named before the run were dropped by the filters; the results are below.**

- Named before the run, not made here: `prime` against `placebo` on `wrong` (arm `prime` was not run; arm `placebo` was not run).
- Named before the run, not made here: `prime` against `placebo` on `right` (task `right` was not run; arm `prime` was not run; arm `placebo` was not run).

Closest to the truth on every question: **Four overconfidence researchers**.

<sub>Trial `prime`, run 2026-12-19-0830 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

10 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 20 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**How many of 10 will it get wrong?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 5.5 | 5.0 to 6.0 | – |
| Four overconfidence researchers | 3.7 | 3.2 to 4.2 | -1.8 (-2.5 to -1.1) |

Each dot is the mean of 10 copies. Truth: about 0.16.

## Limits

- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- A model was asked to interpret this run and the step failed (rejected after one retry: the headline is 36 words once the facts are filled in; it may have at most 30. Point at one comparison and write fewer words of your own); this report has no interpretation.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 4 x2, 5 x1, 6 x7 | 0 |
| Four overconfidence researchers | 3 x5, 4 x3, 5 x2 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
