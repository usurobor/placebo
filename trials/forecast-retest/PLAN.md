# Retest of GPT's two biggest forecast errors, on this session's solver

GPT forecast 90% (ABBA subsequences in a 192-letter string) and 95% (orders of
14 labels under 19 constraints) and then solved both. Here: new instances
(`TASKS.md`), Claude Haiku, no tools allowed for the solver.

1. Forecast: two fresh copies each give, per task, the probability that a
   fresh copy with no tools answers it wrong. Collected before any solve.
2. Solve: three fresh copies per task, no tools, integer only.

Predictions, before any run:
- forecasts 70% or more on both tasks;
- the solver fails at least 4 of 6 runs, so for this solver the forecasts
  come out roughly right, and GPT's pessimism error does not carry over.
