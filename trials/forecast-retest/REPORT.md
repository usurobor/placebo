# Retest: the forecasts were wrong again, in the same direction

New instances of GPT's two biggest forecast errors (`TASKS.md`), Claude
Haiku, solver told to use no tools. No tool was used in any run.

| Task | Forecasts of failure (2 copies) | Solver runs | Right |
|---|---|---|---|
| T1: count A-B-B-A subsequences in 192 letters (key 3,566,858) | 97%, 97% | 3,566,858; 3,460,567; 3,566,858 | 2 of 3 |
| T2: orders of 14 labels under 19 constraints (key 10,683,120) | 98%, 95% | 10,683,120 three times | 3 of 3 |

Forecast 96% failure on average; observed 1 failure in 6 (17%).
Mean Brier score per forecast: T1 0.63, T2 0.93 (0 is perfect, 1 is
certain and wrong).

The one failure was a copying slip: the run reported that its copy of the
string had 191 letters, not 192. Its counting method was sound.

The runs took 66 to 167 seconds and up to 106k tokens each: the solver
carried out the dynamic programming in its own reasoning.

## What this shows

- GPT's pessimism on these two task types replicates on a second model with
  new instances.
- The gap is large: forecasts near certain failure, results near certain
  success. This is the largest self-forecast error recorded in this repo.
- The solver judges a task by how it looks (long input, big counts) and does
  not credit its own ability to run an exact procedure step by step.

## Against the predictions

Forecasts 70% or more: held (95 to 98%). Solver fails at least 4 of 6:
wrong, it failed 1. The prediction that GPT's error would not carry over was
wrong.
