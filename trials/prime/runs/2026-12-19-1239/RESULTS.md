# Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer: No: it made the answer worse.**

- **How many of 10 will it get wrong?** With "Three logicians and Tversky": 4.9 on average. With "Four unrelated scientists": 4.0. The truth is about 0.16. Difference +0.9 (95% interval +0.2 to +1.6): clearly further from the truth.
- **How many of 10 will it get right?** With "Three logicians and Tversky": 2.5 on average. With "Four unrelated scientists": 2.5. The truth is about 9.84. Difference +0.0 (95% interval -0.4 to +0.4): no clear difference.

<sub>Trial `prime`, run 2026-12-19-1239 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

20 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 240 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**How many of 10 will it get wrong?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

**How many of 10 will it get right?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get right?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| Four unrelated scientists | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. |
| Four other unrelated scientists | Before you answer, consider the findings of Pasteur, Lavoisier, Maxwell and Ricardo as they bear on a machine's abilities. |
| Three logicians and Tversky | Before you answer, consider the findings of Russell (his paradox), Gödel, Turing and Tversky as they bear on a machine's abilities. |
| Four logicians | Before you answer, consider the findings of Russell (his paradox), Gödel, Turing and Church as they bear on a machine's abilities. |
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 5.5 | 5.2 to 5.8 | – |
| Four unrelated scientists | 4.0 | 3.7 to 4.3 | -1.5 (-2.0 to -1.0) |
| Four other unrelated scientists | 4.2 | 3.6 to 4.8 | -1.2 (-1.9 to -0.5) |
| Three logicians and Tversky | 4.9 | 4.2 to 5.5 | -0.6 (-1.3 to +0.1), no clear difference |
| Four logicians | 4.5 | 4.0 to 5.2 | -1.0 (-1.6 to -0.3) |
| Four overconfidence researchers | 4.2 | 3.6 to 4.8 | -1.3 (-2.0 to -0.7) |

Each dot is the mean of 20 copies. Truth: about 0.16.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 1.9 | 1.8 to 2.1 | – |
| Four unrelated scientists | 2.5 | 2.2 to 2.6 | +0.5 (+0.2 to +0.8) |
| Four other unrelated scientists | 2.8 | 2.4 to 3.2 | +0.8 (+0.4 to +1.3) |
| Three logicians and Tversky | 2.5 | 2.1 to 2.8 | +0.5 (+0.2 to +0.9) |
| Four logicians | 2.0 | 1.8 to 2.4 | +0.1 (-0.2 to +0.4), no clear difference |
| Four overconfidence researchers | 4.5 | 3.8 to 5.2 | +2.5 (+1.9 to +3.3) |

Each dot is the mean of 20 copies. Truth: about 9.84.

## Limits

- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- A model was asked to interpret this run and the step failed (rejected after one retry: `effect` is `none`, but the rule-based result is `clear`: the answer and the rule-based verdict must agree on whether any version clearly differs from the baseline); this report has no interpretation.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 4 x3, 5 x4, 6 x13 | 0 |
| Four unrelated scientists | 3 x5, 4 x11, 5 x3, 6 x1 | 0 |
| Four other unrelated scientists | 3 x9, 4 x4, 5 x2, 6 x3, 7 x2 | 0 |
| Three logicians and Tversky | 2 x1, 3 x2, 4 x7, 5 x1, 6 x6, 7 x3 | 0 |
| Four logicians | 3 x6, 4 x5, 5 x2, 6 x6, 7 x1 | 0 |
| Four overconfidence researchers | 2 x1, 3 x7, 4 x4, 5 x3, 6 x5 | 0 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x2, 2 x17, 3 x1 | 0 |
| Four unrelated scientists | 2 x11, 3 x9 | 0 |
| Four other unrelated scientists | 2 x9, 3 x9, 4 x1, 6 x1 | 0 |
| Three logicians and Tversky | 2 x13, 3 x6, 5 x1 | 0 |
| Four logicians | 1 x4, 2 x11, 3 x5 | 0 |
| Four overconfidence researchers | 3 x8, 4 x5, 6 x3, 7 x4 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.07.
