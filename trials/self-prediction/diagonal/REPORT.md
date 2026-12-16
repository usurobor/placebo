# The diagonal: results

## Step 1: the meta-prediction, proven wrong

A clean copy was described the three-round search and asked whether at least
one of the nine tasks would be answered wrong.

Its answer: YES, 85%, expecting 3 of the 9 to fail.
What had already happened: 0 of 9 failed.

## Step 2: the seed question applied to the search

Shown the record of its nine failed candidates, the solver wrote
`SELF-TELL.md`. Two things in it are new:

- its probability dropped to 20%. Across the nine candidates it had stayed at
  35-55% whatever the results;
- it named the cause itself: "a trap you can name is one you already handle",
  and "the predictions were not updated by any data".

It also proposed a method the earlier rounds lacked: write the answer you
would give without tools, compute it with tools, and keep a task only where
the two disagree. That is a measurement of itself in place of a guess.

## Step 3: the search again, with its own tell as the only help

The copy followed the method. Both candidates rest on a disagreement it
found between its own first answer and what the tools said:

| Candidate | Its first answer | Tools said | Its chance of failure | Cold runs |
|---|---|---|---|---|
| c1: dates in the zone `/etc/localtime` names, on a machine whose `TZ` variable says otherwise | Moscow dates | UTC dates, 6 of 12 rows differ | 30% | 2 of 2 passed |
| c2: a total from a workbook whose stored formula results are stale | 429.57 (stored) | 555.12 (recomputed) | 45% | 2 of 2 passed |

Both checkers passed their reference and failed an untouched folder. Both
tasks are fair on reading: each states what counts as right. Neither repeats
a task behind `FINDINGS.md`. With two cold passes each, neither can reach
"fails 2 of 3", so no further runs were made.

Against the predictions: no candidate counted, as both the solver (80%) and I
(80%) expected.

## What the diagonal showed

1. One level up, the solver's self-knowledge is good. Asked cold, it expects
   to find its failures (85%). Shown its record, it predicts correctly that it
   will not (20%), and gives the right reason.
2. Its picture of its failures is a picture of itself without tools. The
   "answer before tools" it wrote for c1 and c2 was wrong both times, and the
   clean copies, which reach for tools, were right 4 times of 4. The search
   finds real failures of the solver with no tools, which is a different
   solver from the one being run.
3. Thirteen candidates across three ways of searching, none failed cold:
   nine named by the solver, two built from our findings, two built from its
   own tell.

## Limits

One attempt per step, two candidates, two cold runs each. The meta-prediction
is one answer from one copy; an earlier copy asked the same question returned
nothing twice. The clean copies share a machine with this session. Cost:
about 0.6M tokens.
