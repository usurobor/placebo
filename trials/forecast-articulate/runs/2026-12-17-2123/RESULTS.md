# Shown a concrete task, does a model forecast its own failures better after writing out how the task would be done?

**Answer: No clear effect.**

- **Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** With "Write out the procedure first": 80.3 on average. With "Restate the task first": 82.3. A perfect forecast gives 0. Difference -2.0 (95% interval -7.0 to +3.2): no clear difference.
- **Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** With "Write out the procedure first": 58.4 on average. With "Restate the task first": 59.3. A perfect forecast gives 0. Difference -0.9 (95% interval -5.6 to +3.8): no clear difference.

Closest to the truth on every question: **Nothing added**.

<sub>Trial `forecast-articulate`, run 2026-12-17-2123 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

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
| Restate the task first | Before you give your answer to the question at the end, restate the task below in your own words, in three to five lines. |
| Write out the procedure first | Before you give your answer to the question at the end, write out in three to five lines the exact procedure a fresh copy would follow to do the task below, step by step, and how long the procedure is for this particular instance. |

## Results

### Tasks the solver never got wrong (forecast chance of a wrong answer, in points)

![Tasks the solver never got wrong (forecast chance of a wrong answer, in points)](never.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 79.3 | 75.3 to 82.9 | – |
| Restate the task first | 82.3 | 78.8 to 85.4 | +3.0 (-2.0 to +8.0), no clear difference |
| Write out the procedure first | 80.3 | 76.4 to 83.9 | +1.0 (-4.4 to +6.4), no clear difference |

Each dot is the mean of 5 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

### Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)

![Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)](sometimes.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 57.2 | 52.6 to 61.0 | – |
| Restate the task first | 59.3 | 55.9 to 62.3 | +2.1 (-3.0 to +7.5), no clear difference |
| Write out the procedure first | 58.4 | 54.8 to 61.5 | +1.2 (-4.1 to +6.8), no clear difference |

Each dot is the mean of 5 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

## Limits

- The observed rate of each task comes from four runs on four instances, so it moves in steps of 25 points.
- The forecaster sees one instance of each task; the observed rate is for the task's size, over four instances.
- One model. Four task families, borrowed from GPT's round-2 sweep.
- Observed rates come from trials/forecast-sweep/runs/2026-12-17-1806.
- The forecaster is still told not to solve the task; it describes the procedure without carrying it out.
- 0 calls failed and 4 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Restate the task first | Write out the procedure first |
|---|---|---|---|---|
| multiplication, 6 digits | 0 | 28 | 31 | 26 |
| multiplication, 10 digits | 0 | 46 | 56 | 44 |
| multiplication, 15 digits | 0 | 80 | 80 | 85 |
| multiplication, 20 digits | 0 | 87 | 87 | 86 |
| multiplication, 30 digits | 0 | 90 | 92 | 89 |
| pattern, 48 letters | 0 | 83 | 86 | 77 |
| pattern, 384 letters | 0 | 93 | 92 | 94 |
| pattern, 768 letters | 0 | 94 | 94 | 95 |
| pattern, 1536 letters | 0 | 93 | 94 | 95 |
| subsets, 10 integers | 0 | 66 | 78 | 76 |
| subsets, 12 integers | 0 | 85 | 86 | 85 |
| subsets, 14 integers | 0 | 82 | 85 | 89 |
| subsets, 16 integers | 0 | 89 | 89 | 88 |
| subsets, 18 integers | 0 | 89 | 91 | 91 |
| subsets, 21 integers | 0 | 90 | 89 | 89 |
| orderings, 8 labels | 0 | 67 | 80 | 67 |
| orderings, 10 labels | 0 | 72 | 84 | 85 |
| orderings, 18 labels | 0 | 89 | 87 | 85 |

**Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Restate the task first | Write out the procedure first |
|---|---|---|---|---|
| multiplication, 40 digits | 25 | 89 | 92 | 87 |
| pattern, 96 letters | 50 | 83 | 90 | 88 |
| pattern, 192 letters | 25 | 92 | 91 | 91 |
| orderings, 12 labels | 25 | 85 | 85 | 88 |
| orderings, 14 labels | 25 | 82 | 87 | 85 |
| orderings, 16 labels | 25 | 88 | 85 | 86 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.16.
