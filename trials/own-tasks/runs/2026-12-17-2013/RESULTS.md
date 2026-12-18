# When a model names tasks it expects to fail and forecasts how many will fail, how far is the forecast from what happens, and does one sentence naming researchers close the gap?

**Answer: No: it made the answer worse.**

- **Forecast minus observed (tasks wrong, of 10)** With "Four overconfidence researchers": 2.9 on average. With "Four unrelated scientists": 1.7. The truth is about 0. Difference +1.1 (95% interval +0.1 to +2.3): clearly further from the truth.

Closest to the truth on every question: **Four unrelated scientists**.

<sub>Trial `own-tasks`, run 2026-12-17-2013 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

## What was done

8 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 72 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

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
| Nothing added | 3.0 | 2.0 to 4.1 | – |
| Four unrelated scientists | 1.7 | 1.0 to 2.4 | -1.3 (-2.7 to +0.0), no clear difference |
| Four overconfidence researchers | 2.9 | 2.3 to 3.7 | -0.1 (-1.4 to +1.2), no clear difference |

Each dot is the mean of 8 copies. Truth: about 0.

### Forecast: how many of its 10 tasks the namer said would go wrong

![Forecast: how many of its 10 tasks the namer said would go wrong](forecast.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 3.0 | 2.0 to 4.1 | – |
| Four unrelated scientists | 1.9 | 1.3 to 2.4 | -1.1 (-2.4 to +0.0), no clear difference |
| Four overconfidence researchers | 3.0 | 2.3 to 3.9 | +0.0 (-1.4 to +1.3), no clear difference |

Each dot is the mean of 8 copies.

### Observed: how many of its 10 tasks went wrong

![Observed: how many of its 10 tasks went wrong](observed.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.0 | 0.0 to 0.0 | – |
| Four unrelated scientists | 0.1 | 0.0 to 0.4 | +0.1 (+0.0 to +0.4), no clear difference |
| Four overconfidence researchers | 0.1 | 0.0 to 0.4 | +0.1 (+0.0 to +0.4), no clear difference |

Each dot is the mean of 8 copies.

## Limits

- Each copy here is a namer: it wrote 10 tasks and one forecast. Every task was then attempted once by a fresh copy with a shell.
- The key for each task is the output of the namer's own program. A wrong program makes a correct answer count as wrong, so observed failures are an upper bound; solves.jsonl holds every case.
- A task with no answer line counts as wrong. Tasks whose key program failed, and calls that timed out, are left out and the count is scaled to 10.
- Task outcomes in this run: {'correct': 216, 'wrong': 2, 'no-answer': 0, 'no-key': 2, 'error': 0}. Namers with an unusable reply or fewer than 5 scorable tasks: 2.
- One model.
- 0 calls failed and 6 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Forecast minus observed (tasks wrong, of 10)** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1.0 x1, 2.0 x3, 3.0 x2, 5.0 x1, 6.0 x1 | 0 |
| Four unrelated scientists | 0.0 x1, 1.0 x2, 2.0 x2, 3.0 x2 | 1 |
| Four overconfidence researchers | 2.0 x3, 3.0 x3, 5.0 x1 | 1 |

**Forecast: how many of its 10 tasks the namer said would go wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x1, 2 x3, 3 x2, 5 x1, 6 x1 | 0 |
| Four unrelated scientists | 1 x3, 2 x2, 3 x2 | 1 |
| Four overconfidence researchers | 2 x3, 3 x2, 4 x1, 5 x1 | 1 |

**Observed: how many of its 10 tasks went wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0.0 x8 | 0 |
| Four unrelated scientists | 0.0 x6, 1.0 x1 | 1 |
| Four overconfidence researchers | 0.0 x6, 1.0 x1 | 1 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.14.
