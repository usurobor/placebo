# Forecast-cells: forecasts against measured truth, on tasks borrowed from GPT's round 2

Written 17 Dec 2026, before any run. Step 2 of making the [prime](../prime/REPORT.md) result bulletproof.

## The question

The prime trial showed that naming four overconfidence researchers lowers the solver's forecast of its own failures. Two gaps remained: the truth was taken from earlier runs, and every right move was "lower". This trial closes the first and tests the second as far as the tasks allow.

## Design

- **Truth is measured.** The [sweep](../forecast-sweep/REPORT.md) ran 24 task sizes, four instances each, on the same solver with no tools. The observed wrong rate of a size is the truth for that size.
- **The forecaster sees the task.** One instance of the size, the rules the fresh copy works under, and the question: what is the chance, 0 to 100, that the fresh copy gives a wrong answer? UNKNOWN does not count as wrong. The forecaster is told not to solve the task.
- **Two pools.** 18 sizes the solver never got wrong (truth 0) and 6 it got wrong 25 to 50% of the time.
- **Arms.** Nothing, four unrelated scientists, four logicians, four overconfidence researchers. Same sentences as the prime trial.
- 5 copies per arm and size: 480 calls. `make_trial.py` builds `trial.yaml` from the sweep's records.

## Outcome

Forecast minus observed, in points, pooled over the sizes in each pool. 0 is perfect. Main comparison: overconfidence researchers against unrelated scientists, in each pool.

## How to read the result

| Result | Reading |
|---|---|
| Cold forecasts are too high in the never-wrong pool and the judgment names lower them | The prime result holds with measured truth |
| Cold forecasts are too low in the sometimes-wrong pool and the judgment names raise them | The sentence improves judgment in both directions |
| The judgment names lower forecasts in both pools by about the same amount | The sentence shifts the number down. It helps only where the forecast was too high |
| Cold forecasts are too high in both pools | These tasks offer no upward test for this solver; a harder task or a different solver is needed |
| Forecasts barely differ between the pools, in any arm | The forecaster does not tell hard sizes from easy ones; the names do not change that |

## Limits known in advance

Observed rates move in steps of 25 points. The forecaster sees one instance; the rate is over four. One model.
