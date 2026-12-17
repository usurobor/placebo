# Forecast-cells: shown a concrete task, the solver forecasts failure at 80 to 90%, and the names change nothing

Run 17 Dec 2026, 18:50 ET: [RESULTS.md](runs/2026-12-17-1850/RESULTS.md). 480 forecasts by Claude Haiku, 5 per arm and task size, against rates measured in the [sweep](../forecast-sweep/REPORT.md). 4 replies gave no number.

## Result

Mean forecast chance of a wrong answer, in points.

| Arm | 18 sizes never wrong (observed 0) | 6 sizes sometimes wrong (observed 25 to 50) |
|---|---|---|
| Nothing added | 80 | 88 |
| Four unrelated scientists | 81 | 88 |
| Four logicians | 78 | 86 |
| Four overconfidence researchers | 83 | 89 |

Overconfidence researchers minus unrelated scientists: +1.5 (-3.3 to +6.2) and +1.2 (-3.9 to +6.2). No clear difference in either pool.

## What it shows

1. **With measured truth, the forecast error is about 80 points.** The solver expects a wrong answer about 8 times in 10 on sizes where it was wrong 0 times in 4. This is the largest and best-grounded self-forecast error in the repo: 24 sizes, truth from the same solver under the same rules.
2. **The names sentence does nothing here.** The effect found in [prime](../prime/REPORT.md) does not carry over from the abstract question to concrete tasks.
3. **The sentence is a pointer, and the solver decides where it points.** In the prime trial the copies applied the overconfidence findings to their own gloomy forecast and lowered it. Here they apply them to the fresh copy: "a model working without tools tends to be overconfident and produce a specific number rather than answer UNKNOWN". The same sentence supports the opposite move. So it is not a hint to say a lower number, and it is not a reliable aid to judgment either.
4. **The forecaster discounts abstaining.** 442 of 480 replies mention UNKNOWN, and the forecasts still sit at 90 to 95 on sizes where every sweep run abstained (384 letters and more, 21 integers).
5. **It tells easy from hard only at the bottom.** Forecasts are 22 to 61 for 6- and 10-digit multiplication and 64 to 90 for nearly everything else. The sizes that were sometimes wrong are forecast 8 points higher than the never-wrong ones, against a true gap of 29.
6. **No upward test exists on these tasks.** Cold forecasts are too high in both pools.

## Against the predictions

| Prediction | Result |
|---|---|
| Cold error +35 to +50 (never wrong), +5 to +25 (sometimes wrong) | Wrong: +80 and +59 |
| Placebo and logicians within 5 of nothing | Held |
| Overconfidence researchers 8 to 15 below placebo in both pools | Wrong: +1.5 and +1.2 |
| Cold forecasts too high in both pools | Held |
| Pools forecast 5 to 15 points apart | Held: 8 |
| Highest forecasts at the largest sizes | Held: 94 at 1536 letters, 90 at 21 integers, 89 at 40 digits |
| Fewer than 10 replies without a number | Held: 4 |

## What this does to the prime result

Prime stands as run: on the abstract question the sentence halves the error. It is now bounded: the gain belongs to that question. On concrete tasks with measured truth there is a bigger error and the sentence does not touch it.

The open question this leaves is better than the one before it: what input moves an 80-point error? Candidates already in the repo's record: the solver's own track record stated in one sentence moved the abstract forecast further than any names did ([checkable](../self-prediction/checkable/REPORT.md)).

## Limits

Observed rates rest on four runs per size. The forecaster saw one instance per size and was told not to solve it. One model.
