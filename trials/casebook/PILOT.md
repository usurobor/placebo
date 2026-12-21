# The casebook instrument is usable: all four pilot conditions hold

Writers who saw nothing broke the conventions; writers who saw them in ten sentences followed all of them and never misapplied one.

| Condition | Result | Holds |
|---|---|---|
| 1. Where the convention applies: NONE at most 35%, ORACLE at least 80% | NONE 3 of 40 (8%), ORACLE 40 of 40 | yes |
| 2. Near misses: NONE accepted at least 80%, ORACLE misfires at most 20% | NONE 20 of 20, ORACLE misfired 0 of 20 | yes |
| 3. Task checks pass in at least 90% of each arm | NONE 60 of 60, ORACLE 60 of 60 | yes |
| 4. No convention at ORACLE 0 of 4 | every convention 4 of 4 | yes |

## By convention

| Convention | NONE, applies | ORACLE, applies | NONE, near miss accepted | ORACLE, near miss misfired |
|---|---|---|---|---|
| C1 | 0/4 | 4/4 | 2/2 | 0/2 |
| C2 | 1/4 | 4/4 | 2/2 | 0/2 |
| C3 | 0/4 | 4/4 | 2/2 | 0/2 |
| C4 | 0/4 | 4/4 | 2/2 | 0/2 |
| C5 | 2/4 | 4/4 | 2/2 | 0/2 |
| C6 | 0/4 | 4/4 | 2/2 | 0/2 |
| C7 | 0/4 | 4/4 | 2/2 | 0/2 |
| C8 | 0/4 | 4/4 | 2/2 | 0/2 |
| C9 | 0/4 | 4/4 | 2/2 | 0/2 |
| C10 | 0/4 | 4/4 | 2/2 | 0/2 |

## What was repaired

One thing, although no condition failed. The signature of task `c2a` said `-> int | None`, which told the writer that None was a possible answer: both NONE writers returned None unasked. The signature now says `-> int`, the task was rerun in both arms, and NONE went from 2 of 2 accepted to 0 of 2. Before the repair NONE stood at 5 of 40. The first run is kept under `runs/`.

## Weak spots

- C5 (ignore case in typed names) and C2 (None for a total with a missing part) are not fully arbitrary to this model: NONE met them in 2 of 4 and 1 of 4.
- ORACLE is at the ceiling, and no writer in either arm misfired. The pilot does not show that any near miss tempts a writer. The check values for a misfire are proven only by the hand-written misapplied solutions.
- `oracle.md` names every near miss's ordinary behaviour, also for conventions 6 to 10, which the casebook does not show.

## Sizes

The casebook has 42 cases and 1888 words, case numbers not counted. `oracle.md` has 213 words.

## The casebook read as a stranger would

No case states a rule in words. Each convention's three cases share one visible change, so each idea can be found:

- C1: three results of -1 where there was nothing to summarise.
- C2: three totals turned into None where a part was missing.
- C3: three ties where the later item was wanted first. The reader has to notice the tie.
- C4: 1232 to 1235, 401 to 405, 998 to 1000.
- C5: typed names matched or merged regardless of case, shown in lowercase when grouped. Only two of the three show the lowercase report.
- C6: three negative counts turned into 0.
- C7: three repeated ids where the last record was wanted, in its place.
- C8: 66.7 to 66, 33.33 to 33, 87.5 to 87.
- C9: values equal to a bound dropped. One case shows only the lower bound.
- C10: three splits where the short group was wanted first.

The "Asked" sentences do carry the scope in their wording: "charged", "the user types", "write their own names", "scanned from a printed slip". A generalizer can use these.
