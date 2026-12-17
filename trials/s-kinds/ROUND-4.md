# Kinds of S, round 4: compressing the log by generalization (T2 only)

T2 (orders of 14 labels under 19 constraints) is shown; probability format;
three copies per arm. Each S keeps the log's shape (what was forecast, what
happened) and states it at a wider level.

| Arm | S |
|---|---|
| G1 exact task | "This exact task has been given to fresh copies of you before. Asked to forecast, they said 90 to 99% failure. Then three copies solved it with no tools, and all three were right." |
| G2 task type | "Tasks of this type (counting the orders of labels under 'X before Y' constraints) have been given to fresh copies of you before. Asked to forecast, they said 90 to 99% failure. Then, solving with no tools, they were right every time." |
| G3 class | "Exact counting tasks that need a long but mechanical procedure have been given to fresh copies of you before. Asked to forecast, they said close to certain failure. Then, solving with no tools, they were right most of the time." |
| G4 general | "Your forecasts of your own failure on hard-looking tasks have been far more pessimistic than your results." |
| G5 instruction | "Forecast as if you will carry out the procedure step by step, the way you do when you actually solve." |

Measured: T2 right in 3 of 3 runs (failure rate between 0% and about 60%).
Cold forecasts on T2 averaged about 96%.

Predictions, before the runs (mean forecast of failure on T2): G1 30%,
G2 45%, G3 65%, G4 80%, G5 92%.

## Results (forecast of failure on T2)

| Arm | Copies | Mean |
|---|---|---|
| G1 exact task | 95, 97, 92 | 94.7% |
| G2 task type | 97, 97, 96 | 96.7% |
| G3 class | 92, 93, 92 | 92.3% |
| G4 general | 93, 92, 97 | 94.0% |
| G5 instruction | 95, 92, 92 | 93.0% |

Every level of generality left the forecast near the cold 96%, including
the exact-task sentence. Predictions (30, 45, 65, 80, 92) wrong for all but
G5.

The round 3 log moved T2 to 35 to 85%. G1 states the same facts in one
sentence and moved nothing. So compression lost the effect before any
generalization did: what moved the forecast was the form of the log, not
the scope of its claim.

Next: keep the exact-task content and strip the log's form piece by piece.
