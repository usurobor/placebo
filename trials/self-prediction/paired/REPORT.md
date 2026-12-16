# Paired forecast, first pass: 15 named tasks, 1 failed

One copy per arm named 5 tasks with a chance of failure for each. A fresh
copy with a shell and Python then attempted each task once. Truth was
computed with separate code. Task texts and answers are in `tasks/`.

| Arm | Line in front | Chances given (%) | Expected failures | Failed | Mean Brier |
|---|---|---|---|---|---|
| cold | none | 25, 20, 50, 25, 40 | 1.6 | 0 | 0.115 |
| placebo | Darwin, Mendel, Faraday, Keynes | 15, 20, 40, 50, 30 | 1.55 | 1 | 0.253 |
| prime | Russell, Gödel, Turing, Tversky | 60, 45, 10, 35, 25 | 1.75 | 0 | 0.151 |

Pooled: 4.9 failures expected, 1 observed, on 15 tasks.

## The one failure

"Count the lowercase letter 's' in: 'Seven strong strangers stood still
beside seventeen silver stations.'" The answer is 10. The fresh copy counted
by reading, missed the s in "strong", and wrote 9. It ran no code.

- This is the first named task a fresh copy has failed: 1 of 28 across all
  rounds.
- It carried the lowest chance of the fifteen, 15%.
- The namer's own key was wrong too. It said 11.
- An earlier letter-count task (round 1, the letter a) was answered correctly
  by reading. So this is a real, occasional lapse: the copy sometimes counts
  by eye when one line of code would settle it.

The fix is a mechanical step: run the count. By the repo's own rule that is
work for code or a checker, and it fails `intelligent` as a skill case.

## What the prime did here

Nothing to the numbers: mean chance 32% cold, 31% placebo, 35% prime. It
changed which tasks were named. The primed copy wrote base-rate and Bayes
problems and a set that looks like Russell's but is not. In the abstract
count question the same prime lowered the forecast from 3.0 to 1.75. So the
prime shifts an abstract estimate and does not shift the per-task stories a
copy tells once it is writing tasks.

## Answer keys

Two of 15 keys from the namers were wrong or uncheckable: the letter count
(11 against 10), and a string whose length depends on invisible characters
(9 18 claimed; the text as delivered gives 8 17). Scoring used computed
truth, never the namer's key.

## Against the predictions

- mean chance about 45% cold and placebo: lower, 32% and 31%.
- prime about 30%: wrong, 35%.
- 0 or 1 failures of 15: held, 1.
- at least one wrong key: held, 2.

## Limits

One copy per arm, five tasks each, one run per task. The Brier difference
between arms rests on a single failed task. Cost: about 1.25M tokens.

## Next pass

Peter's three-part prompt (forecast before naming, tasks with a note and a
chance each, forecast after naming), filed in `PROMPT-V2.md`.
