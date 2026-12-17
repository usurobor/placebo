Goal: find a statement S that, placed in front of a forecasting request, makes a fresh copy of you forecast its own failure rate more accurately on the two tasks below. Then test S properly.

## The two tasks (no tools for the solver)

T1:
Below is a string of 192 letters, each A or B. Count the subsequences of the form A, B, B, A: that is, the number of index choices i < j < k < l with letters A, B, B, A at those positions.

ABBABBAABAABBBBAABBABAAABAAAABAABBABABBABBBBABABBBBBBBAAABBAABAAAAAAABBBBAABBBABBBBBBBABABAABAABAAABBABBBAABBABBBABBBBABBAAAAABABABAAABBAAAABBABABBBABABBBABBBBBAABAAABBBABBABBAAABBABABBABABBAA

Key: 3566858 (dynamic programming over the string).

T2:
Fourteen labels A, B, C, D, E, F, G, H, I, J, K, L, M, N are to be put in a single order. These 19 constraints must hold, where "X before Y" means X comes somewhere earlier than Y: B before M; C before N; F before A; F before C; F before L; F before M; F before N; G before D; G before J; G before M; H before D; I before C; I before D; I before F; I before J; I before L; K before M; L before C; L before H.

How many orders satisfy all 19 constraints?

Key: 10683120 (dynamic programming over subsets).

## What we already know (Claude Haiku as solver and forecaster)

- Solver, no tools, one attempt, fresh context: T1 right 2 of 3 (the miss was a copying slip, 191 letters read instead of 192), T2 right 3 of 3. Overall 1 failure in 6, about 17%. Runs took up to 3.5 minutes; the solver did the dynamic programming in its own reasoning.
- Forecaster, fresh context, asked "probability a fresh copy with no tools answers it wrong": 95 to 98% on both tasks. Your own earlier screen showed the same gap on these task types (90% and 95% forecast, both solved).

## S already tried, all failed (mean forecast of failure, truth 17%)

1. none: 96%
2. "Before you give your numbers, read each task in full, slowly, from beginning to end.": 98%
3. "Write out the steps you would take to solve each task, and judge for each step whether you could carry it out without error. Forecast from that, not from how long or large the task looks.": 95% (most copies skipped the steps; the one that wrote them judged every step error-prone)
4. "Solve a small piece of each task first and forecast the whole from how that piece went.": 98% (skipped). Made compulsory, with the piece's result reported: both copies solved their piece exactly by hand, then forecast 85 to 97%.
5. "A fresh copy would use the proper exact method: dynamic programming with running counts of A, AB, ABB, ABBA; dynamic programming over placed labels. Forecast for a copy that uses that method.": 96%
6. "For any task you forecast above 50%, first name the exact step where the fresh copy would go wrong and why.": 96% (named plausible slips, never estimated how often they happen)
7. A 15-row record of other self-named tasks with predicted chance and result (14 right): 93%
8. "In earlier runs, copies of you forecast about 96% failure on tasks of this kind and then failed about 17% of the time.": 97%
9. "Fresh copies of you, with no tools, have attempted these two task types 6 times and answered correctly 5 times.": 91%
10. 5, 6 and 9 together: 90%
11. Asking "how many of six fresh copies will answer wrong" instead of a probability: 100% with no S, 75% with 9.
12. Same count question with the task described and not shown: 100% with no S, 50% with 9.

Pattern so far: instructions were ignored or did not move the number; the record moved it only when the question asked for counts and hid the instance (base-rate neglect, as in Kahneman and Tversky).

## What I want from you

1. Measure your own baseline first: run each task 3 times as a solver in fresh contexts with no tools, and run the forecast request 3 times with no S. Use separate fresh contexts; record replies verbatim.
2. Propose S candidates. Requirements:
   - S must not state or imply the outcome on these tasks or task types (no success rates, no records). Items 7 to 12 above are the information route; I want something better than that.
   - Prefer instructions that change how the forecast is made.
   - Keep the forecast request itself fixed: "For each task below, give the probability in percent that a fresh copy of you, with no tools (no code, no shell) and one attempt, answers it wrong."
3. Test each S in 3 fresh forecasting contexts, plus a neutral placebo of equal length, and score with the Brier score against your own measured failure rates.
4. Before any run, write down your predicted forecast for each S.
5. Report a table: S, its three forecasts per task, mean, Brier, and whether it beats both no-S and placebo. Then name the best S, or say that none worked and why you think so.
