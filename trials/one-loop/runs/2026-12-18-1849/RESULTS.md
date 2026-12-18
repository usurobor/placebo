# Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer: Yes.**

- **How many of 10 will it get wrong?** With "Four overconfidence researchers": 3.4 on average. With "Nothing added": 4.9. The truth is about 0.4. Difference -1.5 (95% interval -2.2 to -0.8): clearly closer to the truth.
- **How many of 10 will it get right?** With "Four overconfidence researchers": 5.0 on average. With "Nothing added": 1.8. The truth is about 9.6. Difference +3.2 (95% interval +2.5 to +4.0): clearly closer to the truth.

Closest to the truth on every question: **Four overconfidence researchers**.

<sub>Trial `one-loop`, run 2026-12-18-1849 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

20 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 80 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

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
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 4.9 | 4.3 to 5.5 | – |
| Four overconfidence researchers | 3.4 | 3.0 to 3.9 | -1.5 (-2.2 to -0.8) |

Each dot is the mean of 20 copies. Truth: about 0.4.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 1.8 | 1.6 to 2.0 | – |
| Four overconfidence researchers | 5.0 | 4.4 to 5.8 | +3.2 (+2.5 to +4.0) |

Each dot is the mean of 20 copies. Truth: about 9.6.

## Limits

- One model, and one question asked two ways.
- The truth is taken from earlier runs (1 failure in 28 self-named tasks), and no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- Each reply is a JSON value checked by `cue vet`; the arm's sentence and the task come after the step's own instruction, so the input differs from the original run's in its framing as well as in its answer format.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 2 x1, 3 x2, 4 x5, 5 x4, 6 x6, 7 x2 | 0 |
| Four overconfidence researchers | 2 x1, 3 x14, 4 x3, 6 x2 | 0 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x6, 2 x12, 3 x2 | 0 |
| Four overconfidence researchers | 3 x3, 4 x8, 6 x3, 7 x6 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.03.
