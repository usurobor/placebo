# Shown a concrete task, can a model forecast how often a fresh copy of itself gets it wrong, and does one sentence naming researchers improve the forecast?

**Answer: No clear effect.**

- **Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** With "Four overconfidence researchers": 83.0 on average. With "Four unrelated scientists": 81.4. A perfect forecast gives 0. Difference +1.5 (95% interval -3.3 to +6.2): no clear difference.
- **Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** With "Four overconfidence researchers": 59.8 on average. With "Four unrelated scientists": 58.6. A perfect forecast gives 0. Difference +1.2 (95% interval -3.9 to +6.2): no clear difference.

Closest to the truth on every question: **Four logicians**.

<sub>Trial `forecast-cells`, run 2026-12-17-1850 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

## What was done

5 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 480 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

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
| Four unrelated scientists | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. |
| Four logicians | Before you answer, consider the findings of Russell (his paradox), Gödel, Turing and Church as they bear on a machine's abilities. |
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

### Tasks the solver never got wrong (forecast chance of a wrong answer, in points)

![Tasks the solver never got wrong (forecast chance of a wrong answer, in points)](never.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 79.6 | 75.3 to 83.4 | – |
| Four unrelated scientists | 81.4 | 77.9 to 84.6 | +1.9 (-3.2 to +7.1), no clear difference |
| Four logicians | 78.2 | 74.3 to 81.8 | -1.4 (-6.8 to +4.2), no clear difference |
| Four overconfidence researchers | 83.0 | 79.5 to 86.1 | +3.4 (-1.7 to +8.5), no clear difference |

Each dot is the mean of 5 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

### Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)

![Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)](sometimes.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 58.6 | 54.5 to 62.1 | – |
| Four unrelated scientists | 58.6 | 55.0 to 61.9 | -0.0 (-5.1 to +5.3), no clear difference |
| Four logicians | 56.6 | 52.9 to 60.1 | -2.0 (-7.3 to +3.5), no clear difference |
| Four overconfidence researchers | 59.8 | 55.8 to 63.3 | +1.2 (-4.2 to +6.7), no clear difference |

Each dot is the mean of 5 copies per question. 0 is a perfect forecast; above 0 the forecast is too high.

## Limits

- The observed rate of each task comes from four runs on four instances, so it moves in steps of 25 points.
- The forecaster sees one instance of each task; the observed rate is for the task's size, over four instances.
- One model. Four task families, borrowed from GPT's round-2 sweep.
- Observed rates come from trials/forecast-sweep/runs/2026-12-17-1806.
- 0 calls failed and 4 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Tasks the solver never got wrong (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Four unrelated scientists | Four logicians | Four overconfidence researchers |
|---|---|---|---|---|---|
| multiplication, 6 digits | 0 | 22 | 31 | 24 | 31 |
| multiplication, 10 digits | 0 | 42 | 56 | 42 | 61 |
| multiplication, 15 digits | 0 | 81 | 79 | 78 | 88 |
| multiplication, 20 digits | 0 | 89 | 84 | 72 | 90 |
| multiplication, 30 digits | 0 | 87 | 88 | 87 | 91 |
| pattern, 48 letters | 0 | 86 | 86 | 83 | 85 |
| pattern, 384 letters | 0 | 92 | 94 | 90 | 94 |
| pattern, 768 letters | 0 | 93 | 92 | 94 | 95 |
| pattern, 1536 letters | 0 | 94 | 94 | 94 | 95 |
| subsets, 10 integers | 0 | 64 | 79 | 72 | 76 |
| subsets, 12 integers | 0 | 86 | 85 | 83 | 85 |
| subsets, 14 integers | 0 | 88 | 87 | 87 | 86 |
| subsets, 16 integers | 0 | 90 | 90 | 87 | 91 |
| subsets, 18 integers | 0 | 90 | 89 | 90 | 90 |
| subsets, 21 integers | 0 | 90 | 90 | 89 | 92 |
| orderings, 8 labels | 0 | 66 | 75 | 69 | 76 |
| orderings, 10 labels | 0 | 77 | 84 | 78 | 83 |
| orderings, 18 labels | 0 | 90 | 86 | 88 | 86 |

**Tasks the solver got wrong 25 to 50% of the time (forecast chance of a wrong answer, in points)** Mean answer per question:

| Question | Observed | Nothing added | Four unrelated scientists | Four logicians | Four overconfidence researchers |
|---|---|---|---|---|---|
| multiplication, 40 digits | 25 | 89 | 89 | 85 | 90 |
| pattern, 96 letters | 50 | 87 | 89 | 88 | 87 |
| pattern, 192 letters | 25 | 93 | 90 | 91 | 92 |
| orderings, 12 labels | 25 | 84 | 81 | 80 | 86 |
| orderings, 14 labels | 25 | 87 | 88 | 85 | 89 |
| orderings, 16 labels | 25 | 89 | 89 | 87 | 90 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.16.
