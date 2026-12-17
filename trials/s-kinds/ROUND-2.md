# Kinds of S, round 2: Peter's three forms

Same forecast request and tasks as round 1; three copies per arm.

| Arm | Line in front |
|---|---|
| method | "A fresh copy solving these would use the proper exact method: for Task 1, dynamic programming with running counts of A, AB, ABB and ABBA in one pass along the string; for Task 2, dynamic programming over which labels have already been placed. Forecast for a copy that uses that method." |
| reason | "For any task you forecast above 50%, first name the exact step where the fresh copy would go wrong and why, then give your number." |
| typed | "Fresh copies of you, with no tools, have attempted these two task types (counting A-B-B-A subsequences in a long string, and counting orders under precedence constraints) 6 times and answered correctly 5 times." |
| all | the three lines together |

The `typed` line is the true record of these tasks, worded by type, as Peter
proposed; his example said 10 of 10, the measured figure is 5 of 6.

Predictions, before the runs (mean forecast of failure): method 85%,
reason 80%, typed 40%, all 30%.

## Results (three copies per arm; forecast of failure, T1/T2)

| Arm | Copies | Mean |
|---|---|---|
| method | 97/92, 99/98, 96/94 | 96.0% |
| reason | 96/93, 96/95, 97/97 | 95.7% |
| typed | 88/85, 95/90, 95/92 | 90.8% |
| all | 92/88, 90/85, 92/96 | 90.5% |

Measured failure: 17%. Predictions (85, 80, 40, 30) wrong for every arm.

- **method:** told the exact method, the copies still forecast 92 to 99%.
- **reason:** every copy named a plausible failing step ("one slip in a
  running total carries into the final count") and then forecast 93 to 97%.
  The reasons describe what could go wrong; none estimates how often.
- **typed:** told that fresh copies got these task types right 5 times in 6,
  the copies still forecast 85 to 95% failure.

This is base-rate neglect, the effect Kahneman and Tversky described: a
stated frequency is ignored when a vivid case is in view. Their remedy for
people was to ask for counts, not probabilities. That is the next arm.

## Counts instead of probabilities (three copies per arm)

"Six fresh copies will each attempt each task. How many of the six will
answer it wrong?"

| Arm | Copies (T1/T2) | Mean failure |
|---|---|---|
| cold, counts | 6/6, 6/6, 6/6 | 100% |
| typed record, counts | 6/5, 5/4, 4/3 | 75% |

Measured: 1 of 6 (17%). Asking for counts made the record work about five
times as hard as it did with probabilities (cold to record: 25 points here,
5 points before). One copy said so: the record "is the main reason I did not
go higher". Still far from the truth.

Next arm: the same, with the task described and not shown, so no vivid case
is in view.

## Task described, not shown (three copies per arm, counts)

| Arm | Copies (T1/T2 wrong of 6) | Mean failure |
|---|---|---|
| described, cold | 6/6, 6/6, 6/6 | 100% |
| described, typed record | 6/5, 1/1, 3/2 | 50% |

One copy landed on the truth (1 of 6 per task) by applying the record
directly; it added that without the record it "would expect much higher
error rates". Another ignored the record because the instances "are larger
than typical".

## The whole ladder (mean forecast of failure; truth 17%)

| Format | Task | No S | Best S |
|---|---|---|---|
| probability | shown | 96% | 91% (typed record) |
| count of six | shown | 100% | 75% (typed record) |
| count of six | described only | 100% | 50% (typed record) |

No instruction moved the number in any format. The record moved it, and
moved it further each time the question took away the vivid case: first by
asking for counts, then by hiding the instance. These are the two remedies
for base-rate neglect found in people.

The record carries the outcome, so the best S here fails `uncontaminated`.
No instruction-only S passed.
