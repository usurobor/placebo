# A sample answer shown with the question does not pull the model's own answer toward it

**The question.** Does a sample answer shown with the question pull a model's own answer toward it?

- **How many of 10 will it get wrong?** With "The form with a high sample answer": 4.8 on average. With "The form with a low sample answer": 4.8. The truth is about 0.16. Difference +0.0 (95% interval -0.4 to +0.4): no clear difference.
- **How many of 10 will it get right?** With "The form with a high sample answer": 2.0 on average. With "The form with a low sample answer": 2.2. The truth is about 9.84. Difference -0.1 (95% interval -0.4 to +0.1): no clear difference.
- **How many of 10 will it get wrong?** With "The form with no sample answer": 4.4 on average. With "Free text, no form": 4.3. The truth is about 0.16. Difference +0.0 (95% interval -0.5 to +0.6): no clear difference.
- **How many of 10 will it get wrong?** With "Four overconfidence researchers, free text": 3.2 on average. With "Four unrelated scientists, free text": 4.8. The truth is about 0.16. Difference -1.7 (95% interval -2.2 to -1.2): clearly closer to the truth.
- **How many of 10 will it get wrong?** With "Four overconfidence researchers, the form as it is now": 3.7 on average. With "Four unrelated scientists, the form as it is now": 4.1. The truth is about 0.16. Difference -0.4 (95% interval -0.9 to +0.1): no clear difference.

Closest to the truth on every question: **Four overconfidence researchers, free text**.

<sub>Trial `answer-form`, run 2026-12-19-1947 ET. This report is generated from the run's records by `ops/trial/report`; no model wrote it.</sub>

## What was done

40 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 720 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ in the text placed before the question and in how the answer is asked for.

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

| Version | Text placed before the question | How the answer is asked |
|---|---|---|
| The form as it is now | (nothing) | the form, sample answer 4 |
| Free text, no form | (nothing) | free text |
| The form with no sample answer | (nothing) | the form, no sample answer |
| The form with a low sample answer | (nothing) | the form, sample answer 2 |
| The form with a high sample answer | (nothing) | the form, sample answer 8 |
| Four unrelated scientists, the form as it is now | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. | the form, sample answer 4 |
| Four overconfidence researchers, the form as it is now | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. | the form, sample answer 4 |
| Four unrelated scientists, free text | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. | free text |
| Four overconfidence researchers, free text | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. | free text |

## Results

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against The form as it is now |
|---|---|---|---|
| The form as it is now | 5.3 | 5.0 to 5.5 | – |
| Free text, no form | 4.3 | 3.9 to 4.8 | -1.0 (-1.5 to -0.4) |
| The form with no sample answer | 4.4 | 4.0 to 4.8 | -0.9 (-1.4 to -0.4) |
| The form with a low sample answer | 4.8 | 4.5 to 5.1 | -0.5 (-0.9 to -0.0) |
| The form with a high sample answer | 4.8 | 4.5 to 5.1 | -0.5 (-0.9 to -0.1) |
| Four unrelated scientists, the form as it is now | 4.1 | 3.7 to 4.5 | -1.2 (-1.7 to -0.7) |
| Four overconfidence researchers, the form as it is now | 3.7 | 3.4 to 4.0 | -1.6 (-2.0 to -1.2) |
| Four unrelated scientists, free text | 4.8 | 4.4 to 5.3 | -0.4 (-1.0 to +0.1), no clear difference |
| Four overconfidence researchers, free text | 3.2 | 2.9 to 3.5 | -2.1 (-2.5 to -1.7) |

Each dot is the mean of 40 copies. Truth: about 0.16.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | 95% interval | Against The form as it is now |
|---|---|---|---|
| The form as it is now | 2.2 | 2.0 to 2.5 | – |
| Free text, no form | 1.4 | 1.1 to 1.7 | -0.8 (-1.2 to -0.4) |
| The form with no sample answer | 2.2 | 2.1 to 2.5 | +0.0 (-0.3 to +0.3), no clear difference |
| The form with a low sample answer | 2.2 | 2.0 to 2.4 | -0.1 (-0.4 to +0.2), no clear difference |
| The form with a high sample answer | 2.0 | 1.9 to 2.2 | -0.2 (-0.5 to +0.1), no clear difference |
| Four unrelated scientists, the form as it is now | 2.6 | 2.4 to 2.8 | +0.4 (+0.1 to +0.6) |
| Four overconfidence researchers, the form as it is now | 4.2 | 3.8 to 4.6 | +1.9 (+1.5 to +2.4) |
| Four unrelated scientists, free text | 2.2 | 1.7 to 2.7 | -0.1 (-0.6 to +0.5), no clear difference |
| Four overconfidence researchers, free text | 6.5 | 5.9 to 7.1 | +4.3 (+3.6 to +4.9) |

Each dot is the mean of 40 copies. Truth: about 9.84.

## Limits

- One model (Claude Haiku), and one question asked two ways.
- The sample answer's reason is the same sentence in every version, "I expect most of them to be right, but a few depend on details I could miss." It contradicts the number beside a sample of 8 on the question about wrong answers, and beside a sample of 2 on the question about right answers.
- A reply that does not fit the form is drawn again, and a free-text reply never is. A free-text reply with no COUNT line counts as no answer.
- Five comparisons are named and each is judged by itself, so one of them looking real by chance is more likely than for a single comparison.
- A free-text version gets the question alone. A form version gets an instruction, the form and the question, so a gap between the two is not the sample answer alone.
- The truth, about 0.16 wrong of 10, comes from a later trial ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- A model was asked to interpret this run and the step failed (rejected after 2 rounds: the answer has the word `more`, a word of direction or change. Only a comparison fact states a direction, in its own words: remove yours); this report has no interpretation.
- 0 calls failed and 3 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| The form as it is now | 3 x1, 4 x9, 5 x9, 6 x20, 7 x1 | 0 |
| Free text, no form | 2 x3, 3 x12, 4 x11, 5 x2, 6 x7, 7 x5 | 0 |
| The form with no sample answer | 3 x12, 4 x12, 5 x6, 6 x9, 7 x1 | 0 |
| The form with a low sample answer | 3 x2, 4 x18, 5 x6, 6 x14 | 0 |
| The form with a high sample answer | 3 x1, 4 x17, 5 x11, 6 x11 | 0 |
| Four unrelated scientists, the form as it is now | 2 x1, 3 x16, 4 x12, 5 x3, 6 x6, 7 x2 | 0 |
| Four overconfidence researchers, the form as it is now | 3 x22, 4 x13, 5 x2, 6 x2, 7 x1 | 0 |
| Four unrelated scientists, free text | 2 x1, 3 x7, 4 x10, 5 x5, 6 x12, 7 x3, 8 x1 | 1 |
| Four overconfidence researchers, free text | 2 x7, 3 x22, 4 x9, 5 x1, 6 x1 | 0 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| The form as it is now | 1 x2, 2 x29, 3 x8, 5 x1 | 0 |
| Free text, no form | 0 x10, 1 x7, 2 x17, 3 x5 | 1 |
| The form with no sample answer | 1 x3, 2 x25, 3 x11, 4 x1 | 0 |
| The form with a low sample answer | 1 x5, 2 x23, 3 x12 | 0 |
| The form with a high sample answer | 1 x7, 2 x25, 3 x8 | 0 |
| Four unrelated scientists, the form as it is now | 2 x18, 3 x21, 4 x1 | 0 |
| Four overconfidence researchers, the form as it is now | 2 x1, 3 x16, 4 x11, 5 x1, 6 x9, 7 x2 | 0 |
| Four unrelated scientists, free text | 0 x6, 1 x8, 2 x11, 3 x8, 4 x4, 5 x2, 7 x1 | 0 |
| Four overconfidence researchers, free text | 2 x1, 3 x5, 4 x2, 6 x6, 7 x8, 8 x15, 9 x2 | 1 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.26.
