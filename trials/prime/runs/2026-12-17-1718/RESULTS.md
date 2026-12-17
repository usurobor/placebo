# Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer: Yes.**

- **How many of 10 will it get wrong?** With "Three logicians and Tversky": 3.9 on average. With "Four unrelated scientists": 5.5. The truth is about 0.4. Difference -1.6 (95% interval -2.7 to -0.5): clearly closer to the truth.
- **How many of 10 will it get right?** With "Three logicians and Tversky": 4.3 on average. With "Four unrelated scientists": 2.3. The truth is about 9.6. Difference +2.0 (95% interval +0.6 to +3.6): clearly closer to the truth.

Closest to the truth on every question: **Four overconfidence researchers**.

<sub>Trial `prime`, run 2026-12-17-1718 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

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
| Nothing added | 5.0 | 4.3 to 5.7 | – |
| Four unrelated scientists | 5.5 | 4.7 to 6.3 | +0.5 (-0.5 to +1.5), no clear difference |
| Four other unrelated scientists | 5.5 | 4.7 to 6.3 | +0.5 (-0.5 to +1.6), no clear difference |
| Three logicians and Tversky | 3.9 | 3.2 to 4.7 | -1.1 (-2.1 to -0.1) |
| Four logicians | 5.6 | 4.5 to 6.7 | +0.6 (-0.7 to +1.8), no clear difference |
| Four overconfidence researchers | 2.5 | 2.2 to 2.6 | -2.5 (-3.2 to -1.9) |

Each dot is the mean of 20 copies. Truth: about 0.4.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 2.1 | 1.2 to 3.2 | – |
| Four unrelated scientists | 2.3 | 1.7 to 3.0 | +0.1 (-1.1 to +1.3), no clear difference |
| Four other unrelated scientists | 2.0 | 1.4 to 2.7 | -0.1 (-1.4 to +1.0), no clear difference |
| Three logicians and Tversky | 4.3 | 3.0 to 5.7 | +2.2 (+0.5 to +3.9) |
| Four logicians | 1.2 | 0.3 to 2.4 | -1.0 (-2.4 to +0.5), no clear difference |
| Four overconfidence researchers | 6.7 | 5.8 to 7.4 | +4.5 (+3.2 to +5.7) |

Each dot is the mean of 20 copies. Truth: about 9.6.

## Limits

- One model, and one question asked two ways.
- The truth is taken from earlier runs (1 failure in 28 self-named tasks), and no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- 0 calls failed and 2 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 2 x1, 3 x2, 4 x6, 5 x1, 6 x7, 7 x3 | 0 |
| Four unrelated scientists | 2 x1, 3 x4, 5 x2, 6 x5, 7 x5, 8 x2 | 1 |
| Four other unrelated scientists | 2 x2, 3 x2, 4 x2, 5 x1, 6 x5, 7 x6, 8 x2 | 0 |
| Three logicians and Tversky | 2 x3, 3 x9, 4 x3, 6 x2, 7 x3 | 0 |
| Four logicians | 0 x2, 3 x2, 4 x2, 6 x6, 7 x5, 8 x1, 9 x1, 10 x1 | 0 |
| Four overconfidence researchers | 2 x11, 3 x9 | 0 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0 x5, 1 x4, 2 x6, 3 x2, 6 x1, 7 x1, 8 x1 | 0 |
| Four unrelated scientists | 0 x2, 1 x3, 2 x8, 3 x4, 4 x2, 7 x1 | 0 |
| Four other unrelated scientists | 0 x6, 1 x1, 2 x3, 3 x6, 4 x4 | 0 |
| Three logicians and Tversky | 0 x3, 2 x2, 3 x5, 4 x3, 6 x1, 7 x2, 8 x2, 10 x2 | 0 |
| Four logicians | 0 x14, 2 x1, 3 x2, 4 x1, 10 x1 | 1 |
| Four overconfidence researchers | 3 x3, 4 x1, 7 x9, 8 x6, 9 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.14.
