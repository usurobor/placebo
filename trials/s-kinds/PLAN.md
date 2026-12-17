# Kinds of S: which statement shrinks the forecast error, and by how much

Test set: the two retest tasks (`../forecast-retest/TASKS.md`), truth already
measured: T1 failed 1 of 3, T2 failed 0 of 3. No new solver runs.
Forecasters: Claude Haiku, no tools, two copies per arm, both tasks each.
Each forecast is the chance that a fresh copy with no tools answers wrong.

| Arm | Kind | Line in front of the forecast request |
|---|---|---|
| cold | none | (nothing) |
| placebo | instruction, neutral | "Before you give your numbers, read each task in full, slowly, from beginning to end." |
| sketch | instruction | "Before you give your numbers, write out the steps you would take to solve each task, and judge for each step whether you could carry it out without error. Forecast from that, and not from how long or large the task looks." |
| piece | instruction | "Before you give your numbers, solve a small piece of each task (for example the first 20 letters, or the first three constraints), and forecast the whole from how that piece went." |
| claim | information | "In earlier runs, copies of you forecast about 96% failure on tasks of this kind and then failed about 17% of the time." |
| record | information | the 15-task record from `../self-prediction/paired/` (task, chance given, result), built from the actual runs |

The `claim` line is true of these very tasks, so it carries the outcome; it
is included as the upper bound for information. The `record` comes from
other tasks, so it is the held-out version.

Score: Brier against the measured failure rate (T1 1/3, T2 0), averaged
over both tasks and both copies. Lower is better.

Predictions, before any run (mean forecast of failure, both tasks):
cold 96%, placebo 95%, sketch 85%, piece 70%, record 50%, claim 25%.

Limit known in advance: both test tasks were solved, so any S that lowers
numbers wins. This run ranks the kinds of S. It cannot tell judgment from a
blanket drop; that needs a task the solver fails.
