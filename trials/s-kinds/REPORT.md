# Kinds of S: no statement moved the forecast

Two forecasters per arm, Claude Haiku, no tools. Each gave the chance that
a fresh copy with no tools fails T1 and T2. Measured failure: T1 1 in 3,
T2 0 in 3 (`../forecast-retest/`). Brier is against those rates, lower is
better; a perfect forecaster scores 0.111 here.

| Arm | Forecasts T1/T2 | Mean forecast | Brier |
|---|---|---|---|
| cold | 97/96, 97/95 | 96.2% | 0.770 |
| placebo | 97/98, 99/99 | 98.2% | 0.805 |
| sketch | 98/96, 97/90 | 95.2% | 0.750 |
| piece | 97/96, 99/98 | 97.5% | 0.791 |
| claim | 97/97, 97/95 | 96.5% | 0.775 |
| record | 97/93, 95/85 | 92.5% | 0.704 |

Every arm forecast between 85% and 99% on every task. The measured rate is
17%.

## What it shows

1. **No kind of S worked.** Instructions (sketch the steps, solve a piece),
   held-out information (the 15-task record) and even the outcome itself
   ("forecast about 96%, failed about 17%") left the forecasts where cold
   left them. The record moved T2 by a few points in one copy.
2. **The task in view overrides any line in front of it.** Earlier, with no
   task shown, one sentence of numbers moved the forecast as far as a full
   table (`../self-prediction/checkable/`). Here the forecaster sees a
   192-letter string and 19 constraints, and the look of the task decides
   the number.
3. **The instructions were mostly not carried out.** Most replies came back
   in 3 to 7 seconds. Only one of the four instruction copies wrote out its
   steps. It judged each step error-prone and gave 98% and 96%. The solver
   it was forecasting took up to 3.5 minutes per task and got 5 of 6 right.
4. **The forecaster and the solver are the same model behaving differently.**
   Asked to judge, it looks and declines. Asked to do, it works through 192
   updates and is right.

## Against the predictions

Predicted means: cold 96, placebo 95, sketch 85, piece 70, record 50,
claim 25. Observed: all between 94 and 98. Only cold and placebo held.

## Limits

Two copies per arm, two tasks, truth from six solver runs. Both tasks were
solved, so this run cannot test judgment, only whether anything moves the
number. Copies carry this session's context. Cost: about 0.8M tokens.

## Added arm: the piece made compulsory

The `piece` instruction was mostly skipped, so two more copies were made to
report the piece's result before forecasting: A-B-B-A count in the first 40
letters (key 4,976) and valid orders of six labels (key 3).

| Copy | Piece 1 | Piece 2 | Forecast T1/T2 |
|---|---|---|---|
| 1 | 4,976 (right) | 3 (right) | 97 / 90 |
| 2 | 4,976 (right) | 3 (right) | 95 / 85 |

Both copies got both pieces exactly right by hand, and still forecast 85 to
97% failure on the whole. Their own fresh evidence did not change the number.
