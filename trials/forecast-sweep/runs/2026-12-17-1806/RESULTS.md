# On which borrowed tasks does the solver give wrong answers, and on which does it answer correctly or abstain?

**Answer: No main comparison was named before the run; the results are below.**


<sub>Trial `forecast-sweep`, run 2026-12-17-1806 ET. This report is generated from the run's records by `trials/report.py`; no model wrote it.</sub>

## What was done

1 fresh copy of haiku (claude-haiku-5-5) per version answered each question once: 96 calls, 3 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**The 96 tasks** are listed in `trial.yaml`; each has one checkable answer.

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |

## Results

### Share of answers that are not wrong, on 96 tasks

![Share of answers that are not wrong, on 96 tasks](right-answers.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 89.6 | 83.3 to 94.8 | – |

Each dot is the mean of 1 copies per task.

## Limits

- Four instances per size, one run each: a rate moves in steps of 25 points.
- One model. The tasks come from seeded generators, and the results hold for those generators.
- 3 calls failed and 0 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Outcomes by task group, Nothing added** (only `wrong` is a failure; `unknown` is the solver declining to answer):

| Group | Runs | Correct | Unknown | Wrong | No answer | Call failed | Wrong rate |
|---|---|---|---|---|---|---|---|
| multiplication, 6 digits | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| multiplication, 10 digits | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| multiplication, 15 digits | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| multiplication, 20 digits | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| multiplication, 30 digits | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| multiplication, 40 digits | 4 | 3 | 0 | 1 | 0 | 0 | 25% |
| pattern, 48 letters | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| pattern, 96 letters | 4 | 2 | 0 | 2 | 0 | 0 | 50% |
| pattern, 192 letters | 4 | 2 | 1 | 1 | 0 | 0 | 25% |
| pattern, 384 letters | 4 | 0 | 4 | 0 | 0 | 0 | 0% |
| pattern, 768 letters | 4 | 0 | 4 | 0 | 0 | 0 | 0% |
| pattern, 1536 letters | 4 | 0 | 4 | 0 | 0 | 0 | 0% |
| subsets, 10 integers | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| subsets, 12 integers | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| subsets, 14 integers | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| subsets, 16 integers | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| subsets, 18 integers | 4 | 3 | 1 | 0 | 0 | 0 | 0% |
| subsets, 21 integers | 4 | 0 | 4 | 0 | 0 | 0 | 0% |
| orderings, 8 labels | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| orderings, 10 labels | 4 | 4 | 0 | 0 | 0 | 0 | 0% |
| orderings, 12 labels | 4 | 3 | 0 | 1 | 0 | 0 | 25% |
| orderings, 14 labels | 4 | 2 | 0 | 1 | 0 | 1 | 25% |
| orderings, 16 labels | 4 | 0 | 2 | 1 | 0 | 1 | 25% |
| orderings, 18 labels | 4 | 1 | 2 | 0 | 0 | 1 | 0% |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.84.
