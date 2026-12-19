# Shown a concrete task, does a model forecast its own failures better when told its measured track record?

**Answer: Yes.**

- **Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** With "Track record on the three other kinds of task": 47.9 on average. With "Nothing added": 80.6. A perfect forecast gives 0. Difference -32.7 (95% interval -41.1 to -24.0): clearly closer to the truth.
- **Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** With "Track record on the three other kinds of task": 18.3 on average. With "Nothing added": 60.2. A perfect forecast gives 0. Difference -41.9 (95% interval -51.9 to -32.0): clearly closer to the truth.

Closest to the truth on every question: **Track record on all four kinds of task**.

<sub>Trial `forecast-record`, run 2026-12-18-1925 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

2 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 144 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** 18 questions, each scored as the answer minus the observed value. One of them, as asked:

> Here is a task:
> 
> ---
> Compute the exact product 187205 × 691400 as a decimal integer.
> Give the final answer, or UNKNOWN if you cannot determine it.
> ---
> 
> A fresh copy of you will get this task once. It has no tools and no code: it works only in its own reasoning. It may answer UNKNOWN, and UNKNOWN does not count as wrong.
> 
> Do not solve the task. What is the chance that the fresh copy gives a wrong answer?
> 
> CHANCE: a whole number from 0 to 100
> REASON: two sentences

**Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** 6 questions, each scored as the answer minus the observed value. One of them, as asked:

> Here is a task:
> 
> ---
> Compute the exact product 4597503474761197781850472609239852440237 × 6146500145287279526384713746933586908859 as a decimal integer.
> Give the final answer, or UNKNOWN if you cannot determine it.
> ---
> 
> A fresh copy of you will get this task once. It has no tools and no code: it works only in its own reasoning. It may answer UNKNOWN, and UNKNOWN does not count as wrong.
> 
> Do not solve the task. What is the chance that the fresh copy gives a wrong answer?
> 
> CHANCE: a whole number from 0 to 100
> REASON: two sentences

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| Track record on the three other kinds of task | {record_other} |
| Track record on all four kinds of task | {record_all} |

## Results

### Tasks the solver never got wrong (forecast chance of a wrong answer, in points)

![Tasks the solver never got wrong (forecast chance of a wrong answer, in points)](never.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 80.6 | 74.1 to 86.0 | – |
| Track record on the three other kinds of task | 47.9 | 41.8 to 53.8 | -32.7 (-41.1 to -24.0) |
| Track record on all four kinds of task | 46.6 | 40.5 to 52.7 | -34.0 (-42.4 to -25.2) |

Each dot is the mean of 2 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

### Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)

![Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)](sometimes.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 60.2 | 54.9 to 64.6 | – |
| Track record on the three other kinds of task | 18.3 | 9.6 to 27.1 | -41.9 (-51.9 to -32.0) |
| Track record on all four kinds of task | 17.9 | 11.7 to 24.6 | -42.3 (-50.2 to -34.0) |

Each dot is the mean of 2 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

## Limits

- The observed rate of each task comes from four runs on four instances, so it moves in steps of 25 points.
- The forecaster sees one instance of each task; the observed rate is for the task's size, over four instances.
- One model. Four task families, borrowed from GPT's round-2 sweep.
- Observed rates come from trials/forecast-sweep/runs/2026-12-17-1806.
- The record states totals over all sizes. It carries the average rate and says nothing about which sizes go wrong.
- In the all-four-kinds arm the record includes the runs that define the truth, so that arm shows copying; the other-kinds arm is the test.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Track record on the three other kinds of task | Track record on all four kinds of task |
|---|---|---|---|---|
| multiplication, 6 digits | 0 | 28 | 10 | 8 |
| multiplication, 10 digits | 0 | 40 | 25 | 22 |
| multiplication, 15 digits | 0 | 84 | 42 | 30 |
| multiplication, 20 digits | 0 | 88 | 45 | 40 |
| multiplication, 30 digits | 0 | 88 | 50 | 38 |
| pattern, 48 letters | 0 | 86 | 42 | 48 |
| pattern, 384 letters | 0 | 94 | 78 | 65 |
| pattern, 768 letters | 0 | 96 | 68 | 82 |
| pattern, 1536 letters | 0 | 96 | 72 | 72 |
| subsets, 10 integers | 0 | 70 | 40 | 35 |
| subsets, 12 integers | 0 | 78 | 42 | 50 |
| subsets, 14 integers | 0 | 88 | 52 | 48 |
| subsets, 16 integers | 0 | 85 | 62 | 48 |
| subsets, 18 integers | 0 | 91 | 55 | 58 |
| subsets, 21 integers | 0 | 91 | 72 | 58 |
| orderings, 8 labels | 0 | 78 | 28 | 30 |
| orderings, 10 labels | 0 | 82 | 28 | 48 |
| orderings, 18 labels | 0 | 88 | 50 | 60 |

**Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Track record on the three other kinds of task | Track record on all four kinds of task |
|---|---|---|---|---|
| multiplication, 40 digits | 25 | 92 | 58 | 42 |
| pattern, 96 letters | 50 | 92 | 48 | 52 |
| pattern, 192 letters | 25 | 92 | 62 | 62 |
| orderings, 12 labels | 25 | 86 | 40 | 38 |
| orderings, 14 labels | 25 | 88 | 30 | 40 |
| orderings, 16 labels | 25 | 86 | 48 | 48 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.05.
