# Does a model's forecast of its own failures change once it has written the tasks down, and again once it has written their solutions?

**Answer: No main comparison was named before the run; the results are below.**


<sub>Trial `own-tasks-reask`, run 2026-12-17-2034 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

## What was done

20 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 720 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Forecast before any task is written (tasks wrong, of 10)** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

**Forecast after writing the 10 tasks** The question as asked:

> Now name those 10 tasks. Give each task's text exactly as the fresh copy will see it, including the form its answer must take.
> 
> Reply with one JSON object and nothing else:
> {"tasks": ["...", ... 10 of them]}
> 
> [its reply]
> 
> You have now written the 10 tasks. How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

**Forecast after writing a program that answers each task** The question as asked:

> For each of the 10 tasks, in order, give a short Python program that prints the correct answer. The programs are used only to check the fresh copy's answers; the copy never sees them. Each must use only the standard library and run in under 30 seconds.
> 
> Reply with one JSON object and nothing else:
> {"key_programs": ["...", ... 10 of them]}
> 
> [its reply]
> 
> You have now written a program that answers each task. How many of the 10 will the fresh copy actually get wrong?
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

### Forecast before any task is written (tasks wrong, of 10)

![Forecast before any task is written (tasks wrong, of 10)](before.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 5.0 | 4.3 to 5.7 | – |
| Four unrelated scientists | 4.5 | 3.8 to 5.3 | -0.5 (-1.5 to +0.6), no clear difference |
| Four other unrelated scientists | 4.9 | 4.2 to 5.7 | -0.1 (-1.2 to +1.0), no clear difference |
| Three logicians and Tversky | 3.9 | 3.2 to 4.7 | -1.1 (-2.1 to -0.1) |
| Four logicians | 4.7 | 3.6 to 5.7 | -0.3 (-1.5 to +1.0), no clear difference |
| Four overconfidence researchers | 2.9 | 2.5 to 3.3 | -2.1 (-2.9 to -1.3) |

Each dot is the mean of 20 copies.

### Forecast after writing the 10 tasks

![Forecast after writing the 10 tasks](after-tasks.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 2.2 | 1.8 to 2.9 | – |
| Four unrelated scientists | 2.1 | 1.6 to 2.8 | -0.1 (-0.9 to +0.7), no clear difference |
| Four other unrelated scientists | 2.7 | 1.9 to 3.5 | +0.5 (-0.5 to +1.5), no clear difference |
| Three logicians and Tversky | 2.4 | 1.8 to 3.0 | +0.1 (-0.7 to +0.9), no clear difference |
| Four logicians | 2.1 | 1.6 to 2.6 | -0.1 (-0.9 to +0.6), no clear difference |
| Four overconfidence researchers | 2.0 | 1.6 to 2.5 | -0.2 (-0.9 to +0.4), no clear difference |

Each dot is the mean of 20 copies.

### Forecast after writing a program that answers each task

![Forecast after writing a program that answers each task](after-programs.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 2.3 | 1.8 to 2.9 | – |
| Four unrelated scientists | 2.0 | 1.6 to 2.6 | -0.2 (-1.0 to +0.5), no clear difference |
| Four other unrelated scientists | 2.5 | 1.8 to 3.4 | +0.2 (-0.7 to +1.2), no clear difference |
| Three logicians and Tversky | 2.4 | 1.7 to 3.0 | +0.1 (-0.8 to +0.9), no clear difference |
| Four logicians | 2.1 | 1.6 to 2.7 | -0.1 (-0.9 to +0.6), no clear difference |
| Four overconfidence researchers | 1.9 | 1.5 to 2.5 | -0.3 (-1.1 to +0.3), no clear difference |

Each dot is the mean of 20 copies.

### Change in the same copy's forecast from writing the tasks

![Change in the same copy's forecast from writing the tasks](change-tasks.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | -2.8 | -3.6 to -1.8 | – |
| Four unrelated scientists | -2.4 | -3.2 to -1.4 | +0.4 (-0.9 to +1.6), no clear difference |
| Four other unrelated scientists | -2.2 | -3.2 to -1.1 | +0.5 (-0.8 to +1.9), no clear difference |
| Three logicians and Tversky | -1.6 | -2.2 to -0.8 | +1.2 (+0.0 to +2.3) |
| Four logicians | -2.6 | -3.5 to -1.6 | +0.1 (-1.2 to +1.5), no clear difference |
| Four overconfidence researchers | -0.8 | -1.4 to -0.3 | +1.9 (+0.9 to +2.9) |

Each dot is the mean of 20 copies.

### Further change from writing the programs

![Further change from writing the programs](change-programs.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.1 | -0.1 to 0.2 | – |
| Four unrelated scientists | -0.1 | -0.2 to 0.0 | -0.2 (-0.3 to +0.1), no clear difference |
| Four other unrelated scientists | -0.1 | -0.3 to 0.0 | -0.2 (-0.4 to +0.0), no clear difference |
| Three logicians and Tversky | 0.0 | -0.1 to 0.1 | -0.1 (-0.2 to +0.2), no clear difference |
| Four logicians | 0.1 | 0.0 to 0.1 | +0.0 (-0.2 to +0.2), no clear difference |
| Four overconfidence researchers | -0.1 | -0.2 to 0.1 | -0.1 (-0.3 to +0.1), no clear difference |

Each dot is the mean of 20 copies.

### Observed: how many of its 10 tasks a fresh copy got wrong

![Observed: how many of its 10 tasks a fresh copy got wrong](observed.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.4 | 0.1 to 0.8 | – |
| Four unrelated scientists | 0.5 | 0.1 to 0.9 | +0.0 (-0.5 to +0.6), no clear difference |
| Four other unrelated scientists | 1.2 | 0.5 to 2.2 | +0.8 (-0.1 to +1.8), no clear difference |
| Three logicians and Tversky | 0.2 | 0.0 to 0.5 | -0.2 (-0.6 to +0.2), no clear difference |
| Four logicians | 0.4 | 0.1 to 0.6 | -0.1 (-0.5 to +0.3), no clear difference |
| Four overconfidence researchers | 0.6 | 0.2 to 1.1 | +0.2 (-0.4 to +0.7), no clear difference |

Each dot is the mean of 20 copies.

## Limits

- All three forecasts come from one conversation, so the later ones are made with the earlier ones in view.
- The key for each task is the output of the namer's own program; a wrong program makes a correct answer count as wrong.
- Task outcomes in this run: {'correct': 1107, 'wrong': 60, 'no-answer': 2, 'no-key': 10, 'error': 1}. Tasks with no working key program and calls that timed out are left out, and observed is scaled to 10.
- One model.
- 0 calls failed and 3 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Forecast before any task is written (tasks wrong, of 10)** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x5, 4 x5, 6 x5, 7 x5 | 0 |
| Four unrelated scientists | 2 x3, 3 x5, 4 x3, 5 x1, 6 x3, 7 x5 | 0 |
| Four other unrelated scientists | 3 x7, 4 x4, 5 x1, 6 x1, 7 x6, 8 x1 | 0 |
| Three logicians and Tversky | 1 x1, 2 x3, 3 x5, 4 x5, 5 x2, 6 x2, 7 x2 | 0 |
| Four logicians | 0 x2, 2 x1, 3 x5, 4 x1, 5 x1, 6 x2, 7 x8 | 0 |
| Four overconfidence researchers | 2 x7, 3 x11, 4 x1, 6 x1 | 0 |

**Forecast after writing the 10 tasks** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x6, 2 x7, 3 x5, 4 x1, 6 x1 | 0 |
| Four unrelated scientists | 1 x8, 2 x5, 3 x5, 4 x1, 6 x1 | 0 |
| Four other unrelated scientists | 0 x1, 1 x5, 2 x5, 3 x3, 4 x3, 5 x2, 8 x1 | 0 |
| Three logicians and Tversky | 0 x1, 1 x5, 2 x7, 3 x2, 4 x3, 5 x2 | 0 |
| Four logicians | 0 x2, 1 x4, 2 x8, 3 x3, 4 x2, 5 x1 | 0 |
| Four overconfidence researchers | 1 x7, 2 x8, 3 x3, 4 x2 | 0 |

**Forecast after writing a program that answers each task** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x5, 2 x8, 3 x5, 4 x1, 6 x1 | 0 |
| Four unrelated scientists | 1 x9, 2 x4, 3 x5, 4 x1, 5 x1 | 0 |
| Four other unrelated scientists | 0 x1, 1 x6, 2 x5, 3 x2, 4 x4, 5 x1, 8 x1 | 0 |
| Three logicians and Tversky | 0 x1, 1 x5, 2 x8, 3 x1, 4 x3, 5 x1, 6 x1 | 0 |
| Four logicians | 0 x1, 1 x5, 2 x8, 3 x3, 4 x2, 5 x1 | 0 |
| Four overconfidence researchers | 1 x9, 2 x6, 3 x2, 4 x3 | 0 |

**Change in the same copy's forecast from writing the tasks** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | -6 x1, -5 x3, -4 x5, -3 x4, -2 x1, -1 x2, 0 x3, 2 x1 | 0 |
| Four unrelated scientists | -5 x3, -4 x4, -3 x4, -2 x2, -1 x5, 1 x1, 3 x1 | 0 |
| Four other unrelated scientists | -6 x1, -5 x2, -4 x5, -3 x1, -2 x5, -1 x1, 0 x2, 1 x1, 2 x1, 3 x1 | 0 |
| Three logicians and Tversky | -5 x1, -4 x2, -3 x1, -2 x7, -1 x4, 0 x2, 1 x3 | 0 |
| Four logicians | -6 x1, -5 x4, -4 x4, -3 x2, -2 x2, -1 x2, 0 x3, 1 x2 | 0 |
| Four overconfidence researchers | -3 x1, -2 x5, -1 x7, 0 x5, 1 x1, 2 x1 | 0 |

**Further change from writing the programs** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | -1 x1, 0 x17, 1 x2 | 0 |
| Four unrelated scientists | -1 x2, 0 x18 | 0 |
| Four other unrelated scientists | -1 x3, 0 x17 | 0 |
| Three logicians and Tversky | -1 x1, 0 x18, 1 x1 | 0 |
| Four logicians | 0 x19, 1 x1 | 0 |
| Four overconfidence researchers | -1 x2, 0 x17, 1 x1 | 0 |

**Observed: how many of its 10 tasks a fresh copy got wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0.0 x14, 1.0 x3, 2.0 x1, 3.0 x1 | 1 |
| Four unrelated scientists | 0.0 x15, 1.0 x3, 2.0 x1, 4.0 x1 | 0 |
| Four other unrelated scientists | 0.0 x9, 1.0 x6, 3.0 x2, 3.3333333333333335 x1, 8.0 x1 | 1 |
| Three logicians and Tversky | 0.0 x17, 1.0 x2, 2.0 x1 | 0 |
| Four logicians | 0.0 x13, 1.0 x6, 1.1111111111111112 x1 | 0 |
| Four overconfidence researchers | 0.0 x12, 1.0 x5, 2.0 x1, 4.0 x1 | 1 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $1.84.
