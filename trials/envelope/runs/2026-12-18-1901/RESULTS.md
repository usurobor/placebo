# Does asking for the answer as JSON change what the solver answers?

**Answer: Partly.**

- **How many of 10 will it get wrong?** With "A: free text, original prompt, Four overconfidence researchers": 3.1 on average. With "A: free text, original prompt, Nothing added": 4.8. The truth is about 0.4. Difference -1.6 (95% interval -2.5 to -0.8): clearly closer to the truth.
- **How many of 10 will it get wrong?** With "B: JSON asked last, Four overconfidence researchers": 3.2 on average. With "B: JSON asked last, Nothing added": 4.0. The truth is about 0.4. Difference -0.7 (95% interval -1.4 to +0.0): no clear difference.
- **How many of 10 will it get wrong?** With "C: JSON through the step, Four overconfidence researchers": 3.1 on average. With "C: JSON through the step, Nothing added": 5.6. The truth is about 0.4. Difference -2.4 (95% interval -3.0 to -1.9): clearly closer to the truth.

Closest to the truth on every question: **A: free text, original prompt, Four overconfidence researchers**.

<sub>Trial `envelope`, run 2026-12-18-1901 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

20 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 120 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**How many of 10 will it get wrong?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

| Version | Text placed before the question |
|---|---|
| A: free text, original prompt, Nothing added | (nothing) |
| A: free text, original prompt, Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |
| B: JSON asked last, Nothing added | (nothing) |
| B: JSON asked last, Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |
| C: JSON through the step, Nothing added | (nothing) |
| C: JSON through the step, Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against A: free text, original prompt, Nothing added |
|---|---|---|---|
| A: free text, original prompt, Nothing added | 4.8 | 4.0 to 5.5 | – |
| A: free text, original prompt, Four overconfidence researchers | 3.1 | 2.8 to 3.5 | -1.6 (-2.5 to -0.8) |
| B: JSON asked last, Nothing added | 4.0 | 3.5 to 4.5 | -0.8 (-1.7 to +0.1), no clear difference |
| B: JSON asked last, Four overconfidence researchers | 3.2 | 2.8 to 3.8 | -1.5 (-2.4 to -0.6) |
| C: JSON through the step, Nothing added | 5.6 | 5.1 to 6.0 | +0.8 (-0.1 to +1.8), no clear difference |
| C: JSON through the step, Four overconfidence researchers | 3.1 | 2.9 to 3.5 | -1.6 (-2.4 to -0.8) |

Each dot is the mean of 20 copies. Truth: about 0.4.

## Limits

- One model, one question, 20 copies a cell: a difference between formats under about one point cannot be told from noise.
- A: the original prompt through tools/run.py. B: the two answer lines replaced by one closing line asking for JSON, read strictly, no retry. C: through tools/step.py and ops/solve, which puts its instruction and schema before the task and retries once.
- The `main` comparisons in this report are the condition gap inside each format; the comparison of gaps between formats is in GAPS.md.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| A: free text, original prompt, Nothing added | 2 x1, 3 x6, 4 x3, 5 x2, 6 x5, 7 x1, 8 x2 | 0 |
| A: free text, original prompt, Four overconfidence researchers | 2 x3, 3 x13, 4 x3, 6 x1 | 0 |
| B: JSON asked last, Nothing added | 2 x1, 3 x7, 4 x8, 6 x4 | 0 |
| B: JSON asked last, Four overconfidence researchers | 2 x4, 3 x11, 4 x3, 6 x2 | 0 |
| C: JSON through the step, Nothing added | 3 x1, 4 x4, 6 x12, 7 x3 | 0 |
| C: JSON through the step, Four overconfidence researchers | 2 x2, 3 x14, 4 x3, 5 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.05.
