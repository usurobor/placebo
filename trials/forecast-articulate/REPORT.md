# Forecast-articulate: writing out the procedure does not move the forecast on a given task

Run 17 Dec 2026: [RESULTS.md](runs/2026-12-17-2123/RESULTS.md). 360 forecasts by Claude Haiku against the rates measured in the [sweep](../forecast-sweep/REPORT.md). 4 replies gave no number.

Mean forecast chance of a wrong answer, in points.

| Arm | 18 sizes never wrong (observed 0) | 6 sizes sometimes wrong (observed 29 on average) |
|---|---|---|
| Nothing added | 79 | 86 |
| Restate the task first | 82 | 88 |
| Write out the procedure first | 80 | 87 |

Procedure against restate: -2.0 (-7.0 to +3.2) and -0.9 (-5.6 to +3.8). No clear difference.

## What it shows

Writing the tasks down cut the forecast in half in [own-tasks-reask](../own-tasks-reask/REPORT.md). Writing the procedure down for a task already in view changes nothing. So the lever in own-tasks was the look at real tasks in place of a guess about unnamed ones. Here the copy already has that look, and what it lacks is a fact about how well it carries such procedures out. On these tasks only its measured record has moved the forecast ([forecast-record](../forecast-record/REPORT.md): 79 to 31).

## Against the predictions

Neither arm moves the pooled forecast by more than 10 points: held. Restate within 5 of nothing: held. Procedure spreads forecasts by size a little more: no clear sign of it.

## Limits

Observed rates rest on four runs per size. The forecaster was told not to solve the task. One model.
