# Forecast-record: does the solver's own track record fix its forecast on concrete tasks?

Written 17 Dec 2026, before any run. Follows [forecast-cells](../forecast-cells/REPORT.md), where forecasts sat about 80 points too high and a sentence naming researchers changed nothing.

## The question

Earlier, on the abstract question, the solver's track record stated in one sentence moved its forecast further than anything else ([checkable](../self-prediction/checkable/REPORT.md)). Does the same hold when the solver is shown a concrete task and the truth is measured?

## Design

Same 24 questions, truth and pools as forecast-cells. Three arms, 5 copies each, 360 calls.

| Arm | Text before the question |
|---|---|
| Nothing added | none |
| Track record on the three other kinds | Totals from the sweep for the three task kinds the shown task does not belong to: how many correct, UNKNOWN, wrong |
| Track record on all four kinds | The same totals over all four kinds |

`make_trial.py` counts the totals from the sweep's records. The other-kinds arm is the test: its record holds none of the runs that define the truth for the shown task. The all-four arm shows how far plain copying of a rate goes.

## Outcome

Forecast minus observed, in points, pooled as before. Main comparison: other-kinds record against nothing, in each pool.

## How to read the result

| Result | Reading |
|---|---|
| The record cuts the error in the never-wrong pool | A fact about itself moves the forecast where a pointer to knowledge did not |
| With the record, forecasts for the sometimes-wrong pool fall below the truth | The solver adopts the stated rate for every task; it gains calibration on average and still cannot tell which task is hard |
| With the record, forecasts for the sometimes-wrong pool stay clearly above those for the never-wrong pool, by about the true gap | The solver combines the record with what it sees in the task |
| The record changes little | The 80-point error resists even its own data |
