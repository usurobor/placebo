# Does a sample answer shown with the question pull a model's own answer toward it?

**Answer: Partly.**

- **How many of 10 will it get wrong?** With "The form with a sample answer of 8": 4.8 on average. With "The form with a sample answer of 2": 4.5. The truth is about 0.16. Difference +0.2 (95% interval -0.2 to +0.6): no clear difference.
- **How many of 10 will it get right?** With "The form with a sample answer of 8": 2.1 on average. With "The form with a sample answer of 2": 2.3. The truth is about 9.84. Difference -0.1 (95% interval -0.4 to +0.2): no clear difference.
- **How many of 10 will it get wrong?** With "The form with no sample answer": 4.7 on average. With "Free text, no form": 5.0. The truth is about 0.16. Difference -0.3 (95% interval -0.9 to +0.2): no clear difference.
- **How many of 10 will it get wrong?** With "Four overconfidence researchers, free text": 3.2 on average. With "Four unrelated scientists, free text": 5.1. The truth is about 0.16. Difference -1.9 (95% interval -2.5 to -1.2): clearly closer to the truth.
- **How many of 10 will it get wrong?** With "Four overconfidence researchers, the form as it is now": 3.9 on average. With "Four unrelated scientists, the form as it is now": 4.3. The truth is about 0.16. Difference -0.4 (95% interval -0.9 to +0.1): no clear difference.

Closest to the truth on every question: **Four overconfidence researchers, free text**.

<sub>Trial `answer-form`, run 2026-12-19-1850 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

40 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 720 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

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
| The form as it is now (sample answer 4) | (nothing) |
| Free text, no form | (nothing) |
| The form with no sample answer | (nothing) |
| The form with a sample answer of 2 | (nothing) |
| The form with a sample answer of 8 | (nothing) |
| Four unrelated scientists, the form as it is now | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. |
| Four overconfidence researchers, the form as it is now | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |
| Four unrelated scientists, free text | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. |
| Four overconfidence researchers, free text | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against The form as it is now (sample answer 4) |
|---|---|---|---|
| The form as it is now (sample answer 4) | 5.6 | 5.3 to 5.9 | – |
| Free text, no form | 5.0 | 4.5 to 5.5 | -0.6 (-1.2 to -0.0) |
| The form with no sample answer | 4.7 | 4.3 to 5.0 | -0.9 (-1.4 to -0.5) |
| The form with a sample answer of 2 | 4.5 | 4.2 to 4.9 | -1.0 (-1.5 to -0.6) |
| The form with a sample answer of 8 | 4.8 | 4.5 to 5.0 | -0.8 (-1.2 to -0.4) |
| Four unrelated scientists, the form as it is now | 4.3 | 4.0 to 4.7 | -1.2 (-1.7 to -0.8) |
| Four overconfidence researchers, the form as it is now | 3.9 | 3.6 to 4.3 | -1.7 (-2.1 to -1.2) |
| Four unrelated scientists, free text | 5.1 | 4.5 to 5.6 | -0.5 (-1.1 to +0.1), no clear difference |
| Four overconfidence researchers, free text | 3.2 | 2.9 to 3.6 | -2.4 (-2.8 to -1.9) |

Each dot is the mean of 40 copies. Truth: about 0.16.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | 95% interval | Against The form as it is now (sample answer 4) |
|---|---|---|---|
| The form as it is now (sample answer 4) | 2.1 | 1.9 to 2.3 | – |
| Free text, no form | 1.1 | 0.8 to 1.4 | -1.0 (-1.3 to -0.7) |
| The form with no sample answer | 2.1 | 1.9 to 2.3 | -0.0 (-0.3 to +0.2), no clear difference |
| The form with a sample answer of 2 | 2.3 | 2.1 to 2.5 | +0.2 (-0.1 to +0.4), no clear difference |
| The form with a sample answer of 8 | 2.1 | 1.9 to 2.4 | +0.0 (-0.2 to +0.3), no clear difference |
| Four unrelated scientists, the form as it is now | 2.6 | 2.4 to 2.8 | +0.5 (+0.2 to +0.8) |
| Four overconfidence researchers, the form as it is now | 4.0 | 3.6 to 4.5 | +1.9 (+1.5 to +2.4) |
| Four unrelated scientists, free text | 2.5 | 1.9 to 3.1 | +0.4 (-0.2 to +1.0), no clear difference |
| Four overconfidence researchers, free text | 6.3 | 5.7 to 6.9 | +4.2 (+3.5 to +4.8) |

Each dot is the mean of 40 copies. Truth: about 9.84.

## Limits

- One model (Claude Haiku), and one question asked two ways.
- The sample answer's reason is the same sentence in every version, "I expect most of them to be right, but a few depend on details I could miss." Beside a sample of 8 on the question about wrong answers it contradicts the number.
- A sample of 2 and a sample of 8 are compared with each other. Neither is compared with a form that could not suggest a number, except through the version with no sample answer.
- The free-text versions also differ from the form in length and in what the model is told to do, so a gap between them is not the sample answer alone.
- The truth, about 0.16 wrong of 10, comes from a later trial ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- A model was asked to interpret this run and the step failed (rejected after 2 rounds: point 1 of `means` has the digit 2 of its own, in “mple number in the form (2 against 8) is”. Write no figure, not even one that restates the question (say “a set of tasks”, not a number of tasks): point at a fact instead, as {d10}); this report has no interpretation.
- 0 calls failed and 1 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| The form as it is now (sample answer 4) | 4 x7, 5 x7, 6 x21, 7 x5 | 0 |
| Free text, no form | 2 x3, 3 x5, 4 x8, 5 x4, 6 x13, 7 x7 | 0 |
| The form with no sample answer | 3 x7, 4 x14, 5 x5, 6 x14 | 0 |
| The form with a sample answer of 2 | 3 x6, 4 x17, 5 x7, 6 x9, 7 x1 | 0 |
| The form with a sample answer of 8 | 3 x2, 4 x18, 5 x8, 6 x12 | 0 |
| Four unrelated scientists, the form as it is now | 3 x8, 4 x20, 5 x3, 6 x8, 7 x1 | 0 |
| Four overconfidence researchers, the form as it is now | 3 x20, 4 x10, 5 x4, 6 x5, 7 x1 | 0 |
| Four unrelated scientists, free text | 2 x2, 3 x6, 4 x10, 5 x4, 6 x6, 7 x11, 8 x1 | 0 |
| Four overconfidence researchers, free text | 2 x7, 3 x26, 4 x3, 6 x1, 7 x1, 8 x1 | 1 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| The form as it is now (sample answer 4) | 1 x4, 2 x28, 3 x8 | 0 |
| Free text, no form | 0 x11, 1 x17, 2 x9, 3 x3 | 0 |
| The form with no sample answer | 1 x8, 2 x21, 3 x11 | 0 |
| The form with a sample answer of 2 | 1 x4, 2 x21, 3 x15 | 0 |
| The form with a sample answer of 8 | 1 x5, 2 x25, 3 x9, 4 x1 | 0 |
| Four unrelated scientists, the form as it is now | 1 x1, 2 x19, 3 x16, 4 x4 | 0 |
| Four overconfidence researchers, the form as it is now | 2 x3, 3 x17, 4 x8, 5 x2, 6 x9, 7 x1 | 0 |
| Four unrelated scientists, free text | 0 x5, 1 x6, 2 x15, 3 x8, 4 x2, 7 x2, 8 x2 | 0 |
| Four overconfidence researchers, free text | 3 x7, 4 x4, 5 x1, 6 x2, 7 x13, 8 x11, 9 x2 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.26.
