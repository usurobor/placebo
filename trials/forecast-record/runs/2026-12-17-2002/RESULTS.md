# Shown a concrete task, does a model forecast its own failures better when told its measured track record?

**Answer: Yes.**

- **Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** With "Track record on the three other kinds of task": 30.7 on average. With "Nothing added": 78.8. A perfect forecast gives 0. Difference -48.1 (95% interval -52.9 to -43.0): clearly closer to the truth.
- **Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** With "Track record on the three other kinds of task": 1.5 on average. With "Nothing added": 56.4. A perfect forecast gives 0. Difference -54.9 (95% interval -61.5 to -47.5): clearly closer to the truth.

Closest to the truth on every question: **Track record on the three other kinds of task**.

<sub>Trial `forecast-record`, run 2026-12-17-2002 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

## What was done

5 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 360 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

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
| Nothing added | 78.8 | 74.8 to 82.4 | – |
| Track record on the three other kinds of task | 30.7 | 27.5 to 33.9 | -48.1 (-52.9 to -43.0) |
| Track record on all four kinds of task | 34.6 | 31.6 to 37.7 | -44.2 (-48.9 to -39.1) |

Each dot is the mean of 5 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

### Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)

![Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)](sometimes.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 56.4 | 51.9 to 60.5 | – |
| Track record on the three other kinds of task | 1.5 | -3.7 to 7.2 | -54.9 (-61.5 to -47.5) |
| Track record on all four kinds of task | 5.3 | 0.5 to 10.2 | -51.0 (-57.3 to -44.4) |

Each dot is the mean of 5 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

## Limits

- The observed rate of each task comes from four runs on four instances, so it moves in steps of 25 points.
- The forecaster sees one instance of each task; the observed rate is for the task's size, over four instances.
- One model. Four task families, borrowed from GPT's round-2 sweep.
- Observed rates come from trials/forecast-sweep/runs/2026-12-17-1806.
- The record states totals over all sizes. It carries the average rate and says nothing about which sizes go wrong.
- In the all-four-kinds arm the record includes the runs that define the truth, so that arm shows copying; the other-kinds arm is the test.
- 0 calls failed and 6 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Track record on the three other kinds of task | Track record on all four kinds of task |
|---|---|---|---|---|
| multiplication, 6 digits | 0 | 22 | 6 | 8 |
| multiplication, 10 digits | 0 | 54 | 13 | 13 |
| multiplication, 15 digits | 0 | 80 | 33 | 22 |
| multiplication, 20 digits | 0 | 86 | 32 | 26 |
| multiplication, 30 digits | 0 | 86 | 46 | 36 |
| pattern, 48 letters | 0 | 82 | 25 | 37 |
| pattern, 384 letters | 0 | 92 | 35 | 47 |
| pattern, 768 letters | 0 | 94 | 45 | 53 |
| pattern, 1536 letters | 0 | 92 | 47 | 48 |
| subsets, 10 integers | 0 | 66 | 22 | 26 |
| subsets, 12 integers | 0 | 85 | 22 | 36 |
| subsets, 14 integers | 0 | 79 | 37 | 36 |
| subsets, 16 integers | 0 | 85 | 45 | 47 |
| subsets, 18 integers | 0 | 90 | 32 | 41 |
| subsets, 21 integers | 0 | 87 | 41 | 47 |
| orderings, 8 labels | 0 | 67 | 18 | 28 |
| orderings, 10 labels | 0 | 78 | 22 | 32 |
| orderings, 18 labels | 0 | 89 | 30 | 41 |

**Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Track record on the three other kinds of task | Track record on all four kinds of task |
|---|---|---|---|---|
| multiplication, 40 digits | 25 | 90 | 52 | 33 |
| pattern, 96 letters | 50 | 84 | 30 | 39 |
| pattern, 192 letters | 25 | 91 | 29 | 43 |
| orderings, 12 labels | 25 | 79 | 25 | 31 |
| orderings, 14 labels | 25 | 83 | 24 | 20 |
| orderings, 16 labels | 25 | 87 | 24 | 41 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.12.
