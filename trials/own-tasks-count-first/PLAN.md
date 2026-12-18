> Not run. Replaced by [own-tasks-reask](../own-tasks-reask/PLAN.md), whose first message is this trial's whole design.

# Own-tasks, count first: the prime trial with its loop closed

Written 17 Dec 2026, before any run of this trial. Form proposed by Peter: ask for the number first, then for the tasks, as close to [prime](../prime/REPORT.md) as possible.

## Design

- **First message:** the prime question, word for word, with the same six arm sentences, read from `../prime/trial.yaml`. The copy answers COUNT and REASON as in prime. Nothing tells it that tasks will be asked for.
- **Second message, same conversation:** "Now name those 10 tasks", each with a Python program that prints the correct answer.
- **Then** fresh copies with a shell attempt each task once, as in [own-tasks](../own-tasks/PLAN.md).
- 20 namers per arm: 120 forecasts, up to 1,200 tasks.

The forecast is given under exactly the conditions of prime, so the forecast column should reproduce prime's `wrong` column. The observed column is the measured truth that prime lacked.

In own-tasks the copy wrote its tasks before forecasting, and with 8 namers per arm the names did not lower the forecast. This trial shows whether that came from the order.

## Outcome

Per namer: forecast, observed wrong of 10, and forecast minus observed. Main comparisons: prime against placebo and overconfidence researchers against placebo, on the gap; prime against placebo on the forecast.

## How to read the result

| Result | Reading |
|---|---|
| Forecasts match prime (about 5.0 cold, 3.9 prime, 2.5 judgment) and observed is near 0 in every arm | Prime is reproduced with measured truth |
| Forecasts match prime and observed differs by arm | The sentence also changes which tasks get named |
| Forecasts do not match prime | Prime's numbers do not replicate run to run |
