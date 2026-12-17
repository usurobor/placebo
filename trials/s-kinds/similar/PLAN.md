# The list S, generalized to similar tasks

1. Three new instances of the same type (12 labels, 15 constraints), keys by
   code (`TASKS.md`). One solver run each, no tools.
2. S = a list of those three attempts, one line each, with the solver's
   answer beside the key, labelled "a similar task". Nothing about T2 itself.
3. Three forecasters see S and T2 (14 labels, 19 constraints) and give the
   chance a fresh copy fails T2.

Comparison: cold 96%; the list for T2 itself 22% (round 5).

Predictions, before any run: the solver gets the three similar tasks right;
the forecast on T2 with the similar-task list is about 35%.

## Results

Solver, no tools: all three similar tasks right (14952, 38976, 584832, each
matching the key; 32 to 92 seconds each).

Forecast of failure on T2 with the similar-task list in front:

| List form | Copies | Mean |
|---|---|---|
| answers beside keys | 92, 93, 93 | 93% |
| right, right, right | 80, 80, 88 | 83% |

For comparison: cold 96%; the same list forms for T2 itself 22% and 27%.

The list moved the forecast only when it was about the exact instance. Three
right answers on three tasks of the same type, two labels and four
constraints smaller, left the forecast at 83 to 93%. Showing the large
correct answers made it slightly worse than bare marks.

Prediction (about 35%): wrong. The effect does not transfer across instances
of a type, so the list S carries the outcome of the task it is about and
fails `uncontaminated`. No PASS.
