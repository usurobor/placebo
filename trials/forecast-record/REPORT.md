# Forecast-record: the track record fixes the level of the forecast and adds nothing about which task is hard

Run 17 Dec 2026: [RESULTS.md](runs/2026-12-17-2002/RESULTS.md). 360 forecasts by Claude Haiku, 5 per arm and task size, against the rates measured in the [sweep](../forecast-sweep/REPORT.md).

## Result

Mean forecast chance of a wrong answer, in points.

| Arm | 18 sizes never wrong (observed 0) | 6 sizes sometimes wrong (observed 29 on average) |
|---|---|---|
| Nothing added | 79 | 86 |
| Track record on the three other kinds of task | 31 | 31 |
| Track record on all four kinds of task | 35 | 35 |

Other-kinds record minus nothing: -48 points (-53 to -43) on the never-wrong sizes, -55 (-62 to -48) on the sometimes-wrong sizes.

## What it shows

1. **One sentence of its own record removes about 50 points of error**, where a sentence naming researchers removed none ([forecast-cells](../forecast-cells/REPORT.md)). The record came from other kinds of task, so the solver carried it over; it did not copy a rate for the task in front of it.
2. **It does not adopt the stated rate.** The record says about 6% wrong; forecasts land near 31, between the record and the cold forecast.
3. **It cannot tell which task is hard.** With the record, both pools are forecast at 31. The sizes it never gets wrong and the sizes it gets wrong a quarter to half the time look the same to it. On the sometimes-wrong sizes the forecast is right on average (31 against 29) because the level happens to match.
4. **What it does read from a task is size.** Within each kind, forecasts rise with size in every arm (multiplication: 6 at 6 digits to 46 at 30 digits). Its wrong answers do not follow size: they sit in a band below the size where it starts to abstain.
5. **The record of the same kinds helps no more than the record of other kinds** (35 against 31).

## Against the predictions

| Prediction | Result |
|---|---|
| Nothing added: 75 to 85 and 85 to 92 | Held: 79 and 86 |
| Other-kinds record: 20 to 40 and 30 to 50 | Held: 31 and 31 |
| All-kinds record: 12 to 30 and 20 to 40 | Never-wrong pool missed: 35. Sometimes-wrong held: 35 |
| The record cuts the never-wrong error by more than half | Held |
| The solver lands between the stated rate and its cold forecast | Held |
| The gap between pools stays at 5 to 15 points | Wrong: it went from 7 to 0 |
| All-kinds forecasts 5 to 15 below other-kinds | Wrong: 4 above |
| Largest sizes keep the highest forecasts | Held |

## Limits

Observed rates rest on four runs per size. One model. The record states totals; a record broken down by size was not tried.
