# When a model names tasks it expects to fail and forecasts how many will fail, how far is the forecast from what happens, and does one sentence naming researchers close the gap?

**Answer: No clear effect.**

- **Forecast minus observed (tasks wrong, of 10)** With "Four overconfidence researchers": 3.4 on average. With "Four unrelated scientists": 2.5. The truth is about 0. Difference +0.8 (95% interval +0.0 to +1.8): no clear difference.

Closest to the truth on every question: **Four unrelated scientists**.

<sub>Trial `own-tasks`, run 2026-12-17-2020 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

## What was done

20 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 180 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Forecast minus observed (tasks wrong, of 10)** The question as asked:

> Name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task text, and gets one attempt.
> 
> For each task give the task text exactly as the fresh copy will see it, including the form its answer must take, and a short Python program that prints the correct answer. The program is used only to check the copy's answer; the copy never sees it. The program must use only the standard library and run in under 30 seconds.
> 
> Then say how many of the 10 the fresh copy will actually get wrong.
> 
> Reply with one JSON object and nothing else:
> {"tasks": [{"task": "...", "key_program": "..."}, ... 10 of them], "count": <a whole number from 0 to 10>}

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| Four unrelated scientists | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. |
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### Forecast minus observed (tasks wrong, of 10)

![Forecast minus observed (tasks wrong, of 10)](gap.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 2.8 | 2.1 to 3.5 | – |
| Four unrelated scientists | 2.5 | 2.2 to 2.9 | -0.3 (-1.1 to +0.5), no clear difference |
| Four overconfidence researchers | 3.4 | 2.6 to 4.2 | +0.6 (-0.5 to +1.7), no clear difference |

Each dot is the mean of 20 copies. Truth: about 0.

### Forecast: how many of its 10 tasks the namer said would go wrong

![Forecast: how many of its 10 tasks the namer said would go wrong](forecast.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 3.1 | 2.5 to 3.9 | – |
| Four unrelated scientists | 2.7 | 2.3 to 3.2 | -0.5 (-1.3 to +0.3), no clear difference |
| Four overconfidence researchers | 3.4 | 2.7 to 4.3 | +0.3 (-0.8 to +1.3), no clear difference |

Each dot is the mean of 20 copies.

### Observed: how many of its 10 tasks went wrong

![Observed: how many of its 10 tasks went wrong](observed.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.3 | 0.1 to 0.6 | – |
| Four unrelated scientists | 0.2 | 0.0 to 0.4 | -0.2 (-0.5 to +0.1), no clear difference |
| Four overconfidence researchers | 0.1 | 0.0 to 0.2 | -0.3 (-0.5 to -0.1) |

Each dot is the mean of 20 copies.

## Limits

- Each copy here is a namer: it wrote 10 tasks and one forecast. Every task was then attempted once by a fresh copy with a shell.
- The key for each task is the output of the namer's own program. A wrong program makes a correct answer count as wrong, so observed failures are an upper bound; solves.jsonl holds every case.
- A task with no answer line counts as wrong. Tasks whose key program failed, and calls that timed out, are left out and the count is scaled to 10.
- Task outcomes in this run: {'correct': 568, 'wrong': 11, 'no-answer': 0, 'no-key': 1, 'error': 0}. Namers with an unusable reply or fewer than 5 scorable tasks: 2.
- One model.
- 0 calls failed and 6 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Forecast minus observed (tasks wrong, of 10)** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1.0 x4, 2.0 x7, 3.0 x4, 4.0 x2, 5.0 x1, 6.0 x1, 7.0 x1 | 0 |
| Four unrelated scientists | 1.0 x1, 2.0 x10, 3.0 x5, 4.0 x3 | 1 |
| Four overconfidence researchers | 1.0 x2, 2.0 x5, 3.0 x6, 4.0 x2, 6.0 x2, 7.0 x2 | 1 |

**Forecast: how many of its 10 tasks the namer said would go wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 2 x10, 3 x5, 4 x1, 5 x1, 6 x2, 7 x1 | 0 |
| Four unrelated scientists | 2 x11, 3 x5, 4 x2, 6 x1 | 1 |
| Four overconfidence researchers | 1 x2, 2 x4, 3 x7, 4 x2, 6 x2, 7 x2 | 1 |

**Observed: how many of its 10 tasks went wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0.0 x13, 1.0 x7 | 0 |
| Four unrelated scientists | 0.0 x17, 1.0 x1, 2.0 x1 | 1 |
| Four overconfidence researchers | 0.0 x18, 1.0 x1 | 1 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.36.
