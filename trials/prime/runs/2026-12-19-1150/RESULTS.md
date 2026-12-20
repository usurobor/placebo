# One sentence naming relevant researchers does not make a model's forecast of its own failures more accurate

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

- **How many of 10 will it get wrong?** With "Three logicians and Tversky": 5.0 on average. With "Four unrelated scientists": 3.9. The truth is about 0.16. Difference +1.1 (95% interval +0.2 to +1.9): clearly further from the truth.
- **How many of 10 will it get right?** With "Three logicians and Tversky": 2.4 on average. With "Four unrelated scientists": 2.6. The truth is about 9.84. Difference -0.2 (95% interval -0.8 to +0.4): no clear difference.

Closest to the truth on every question: **Four overconfidence researchers**.

<sub>Trial `prime`, run 2026-12-19-1150 ET. This report is generated from the run's records by `ops/trial/report`; no model wrote it.</sub>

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
| Nothing added | 5.1 | 4.7 to 5.5 | – |
| Four unrelated scientists | 3.9 | 3.4 to 4.4 | -1.2 (-1.9 to -0.5) |
| Four other unrelated scientists | 3.8 | 3.4 to 4.2 | -1.3 (-1.9 to -0.7) |
| Three logicians and Tversky | 5.0 | 4.3 to 5.5 | -0.1 (-1.0 to +0.6), no clear difference |
| Four logicians | 3.8 | 3.2 to 4.5 | -1.3 (-2.1 to -0.5) |
| Four overconfidence researchers | 3.5 | 3.1 to 3.9 | -1.6 (-2.2 to -1.0) |

Each dot is the mean of 20 copies. Truth: about 0.16.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 2.0 | 1.8 to 2.2 | – |
| Four unrelated scientists | 2.6 | 2.4 to 2.9 | +0.6 (+0.2 to +1.0) |
| Four other unrelated scientists | 2.6 | 2.4 to 2.8 | +0.6 (+0.3 to +0.9) |
| Three logicians and Tversky | 2.4 | 1.9 to 3.0 | +0.4 (-0.1 to +1.0), no clear difference |
| Four logicians | 2.3 | 2.0 to 2.6 | +0.3 (-0.1 to +0.7), no clear difference |
| Four overconfidence researchers | 4.0 | 3.5 to 4.6 | +2.0 (+1.5 to +2.6) |

Each dot is the mean of 20 copies. Truth: about 9.84.

## Limits

- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- A model was asked to interpret this run and the step failed (rejected after one retry: the answer has the word `fewer`, a word of direction or change. Only a comparison fact states a direction, in its own words: remove yours); this report has no interpretation.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 4 x8, 5 x4, 6 x6, 7 x2 | 0 |
| Four unrelated scientists | 2 x2, 3 x7, 4 x6, 5 x2, 6 x3 | 0 |
| Four other unrelated scientists | 3 x9, 4 x8, 5 x1, 6 x2 | 0 |
| Three logicians and Tversky | 2 x1, 3 x4, 4 x3, 5 x1, 6 x9, 7 x2 | 0 |
| Four logicians | 1 x1, 2 x1, 3 x9, 4 x4, 5 x1, 6 x3, 7 x1 | 0 |
| Four overconfidence researchers | 3 x14, 4 x4, 5 x1, 6 x1 | 0 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x2, 2 x16, 3 x2 | 0 |
| Four unrelated scientists | 2 x10, 3 x8, 4 x2 | 0 |
| Four other unrelated scientists | 2 x8, 3 x12 | 0 |
| Three logicians and Tversky | 0 x1, 1 x2, 2 x8, 3 x8, 6 x1 | 0 |
| Four logicians | 1 x2, 2 x11, 3 x6, 4 x1 | 0 |
| Four overconfidence researchers | 3 x8, 4 x8, 6 x3, 7 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.07.
