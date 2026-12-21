# Moves written from the casebook matched it, at 12% of its length

**Can a fresh agent write the moves behind a casebook, so that writers shown only the moves do as well on unseen tasks as writers shown the whole casebook?** On this toy problem, yes: they met the conventions as often (97% against 95%), applied them where they do not belong somewhat less often (20% against 35%), and read about an eighth as many words.

| Writers saw | Applied where it belongs | Applied where it does not belong | Words shown |
|---|---|---|---|
| NONE: nothing | 3 of 40 (8%) | 0 of 20 (0%) | 0 |
| CASEBOOK: all 42 cases | 38 of 40 (95%) | 7 of 20 (35%) | 1933 |
| MOVES: a generalizer's text, three pooled | 116 of 120 (97%) | 12 of 60 (20%) | 221 to 261 |
| ORACLE: the true conventions | 40 of 40 (100%) | 0 of 20 (0%) | 216 |

"Applied where it belongs" is an answer that passed both the task's ordinary checks and the convention's checks. "Applied where it does not belong" is a near-miss task on which the answer did what the convention would do. Every answer in every arm passed the ordinary checks, and none was broken. The near-miss accepted share is the rest of the third column: 100%, 65%, 80%, 100%.

The lead of MOVES over CASEBOOK in the third column is small ground to stand on: there are 10 near-miss tasks, and the two writers of a task mostly answered alike.

## With and without an accepted case

Conventions 1 to 5 had one accepted case showing where the convention stops. Conventions 6 to 10 had none.

| Writers saw | Belongs: 1 to 5 | Belongs: 6 to 10 | Does not belong: 1 to 5 | Does not belong: 6 to 10 |
|---|---|---|---|---|
| CASEBOOK | 18 of 20 | 20 of 20 | 0 of 10 | 7 of 10 |
| MOVES | 56 of 60 | 60 of 60 | 0 of 30 | 12 of 30 |
| ORACLE | 20 of 20 | 20 of 20 | 0 of 10 | 0 of 10 |

Every misapplication, in every arm, was on a convention with no accepted case. The two groups hold different conventions, so the study cannot say how much of this is the accepted case and how much the conventions themselves.

## The three generalizers

| Run | Belongs | Does not belong | Words shown | Right scope | Too wide | Too narrow | Missing | Moves from noise |
|---|---|---|---|---|---|---|---|---|
| MOVES-1 | 38 of 40 | 3 of 20 | 261 | 8 | 1 | 1 | 0 | 0 |
| MOVES-2 | 40 of 40 | 5 of 20 | 221 | 8 | 2 | 0 | 0 | 0 |
| MOVES-3 | 38 of 40 | 4 of 20 | 226 | 6 | 2 | 2 | 0 | 0 |

Each wrote ten moves, and each move maps to one convention. Read by hand (R right, W too wide, N too narrow):

| Convention | 1 | 2 | 3 | What is off |
|---|---|---|---|---|
| C1 empty gives -1 | R | R | R | |
| C2 missing part gives None | R | R | R | |
| C3 later of a tie first | R | R | N | run 3 speaks of ordering only, not of picking one |
| C4 charges round up to 5 | N | R | N | runs 1 and 3 limit it to payment at a counter, desk or machine |
| C5 typed names ignore case | R | R | R | |
| C6 negative count is 0 | R | R | R | |
| C7 last record per id | R | W | W | "repeated records or ids" also reads as covering plain repeated words |
| C8 percentages rounded down | W | W | W | covers percentage changes |
| C9 both bounds left out | R | R | R | |
| C10 short group first | R | R | R | |

No project name slipped in. Some details of the cases did: "codes such as vouchers" (run 2), "at a counter or machine" (run 1), "counter, desk or payment machine" (run 3). Run 1 has 258 words of its own, over the limit of 250.

A right text did not always stop a misapplication: all three state C10 for groups of a fixed size, and writers under runs 1 and 2 still used it when the number of groups was fixed. ORACLE says in words what to do then, and its writers did not.

## Predictions (Claude) and what happened

| Predicted | Happened | Verdict |
|---|---|---|
| CASEBOOK belongs: about 65% | 95% | missed, too low |
| CASEBOOK does not belong: about 35% | 35% | held |
| MOVES belongs: about 70% | 97% | missed, too low |
| MOVES does not belong: about 25% | 20% | held |
| MOVES, with accepted case: about 10% | 0% | missed, too high |
| MOVES, without: about 40% | 40% | held |
| A generalizer recovers 8 of 10 | 10 of 10 in all three | missed, too low |
| Right scope for most of the five with a case | 4, 5, 3 | held |
| Right scope for few of the five without | 4, 3, 3 | missed, most were right |
| At least one noise case becomes a rule | none did | missed |
| Moves at most an eighth of the casebook | 1/7.4, 1/8.7, 1/8.6 | held for two of three |

## One generalizer's text in full (run 2)

> - When matching or grouping by people's names as typed by users, ignore case and use lowercase for grouped keys. Do not extend this to codes such as vouchers, which match exactly.
> - When calculating an amount a customer is charged, round up to the next multiple of 5 cents. Do not round refunds this way.
> - When reporting a percentage, return a whole number, rounding down.
> - When an average, maximum, spread or similar statistic has no matching data, return -1. A sum over no matching records stays 0.
> - When totalling a quantity and any contributing value is missing, return None. When counting values that meet a condition, skip missing ones.
> - When a physical count or stock quantity is negative, treat it as zero, both in per-item output and in totals.
> - When ranking by score, rating or amount, put tied entries in reverse input order, so the later one wins. For chronological ordering, keep tied entries in input order.
> - When reducing repeated records or IDs to one each, keep the latest occurrence and order results by where those latest occurrences appear.
> - When selecting values "between" two limits, exclude both endpoints.
> - When splitting a sequence into fixed-size groups, put any short group first and fill all later groups completely, preserving item order.

## Three misapplications

- CASEBOOK, C7, task `unique_tags` (show each tag once): `list(dict.fromkeys(reversed(lowered)))[::-1]` kept each word's last place instead of its first, and lowercased the tags as well, which is C5 applied where it does not belong either.
- MOVES-2, C8, task `price_change_percent`: `float((new_cents - old_cents) * 100 // old_cents)` cut a change of 12.5% to 12.
- MOVES-1, C10, task `split_crews` (a fixed number of crews): `size + (1 if i >= crews - extra else 0)` gave the extra workers to the last crews instead of the first.

## What the generalizers could not have known

- Where conventions 6 to 10 stop: signed money keeps its sign, plain repeated values keep their first place, a percentage change keeps its decimals, a single limit includes the limit, and a fixed number of groups fills the earlier ones first. No case shows any of these.
- That C4 covers any charge to a customer. All three rejected C4 cases happen to mention a counter, a machine or a front desk. Those phrases were added to bring the cases up to 40 words, so this is a flaw of the casebook as written. The monthly electricity bill (`c4a`) is where it shows: CASEBOOK, MOVES-1 and MOVES-3 writers did not round it.

## Limits

- One model wrote the standard, the casebook and the tasks, knowing all three, and the same family generalized and wrote.
- Ten conventions on small functions, 42 tidy cases. Each rejection differs from the right answer in one visible way, which is much easier than a real review history.
- 2 writers per task, 3 generalizers, no test of significance. Conditions with and without an accepted case were not assigned at random.
- NONE applied no convention where it did not belong, so those errors come from what was shown. ORACLE names what to do on every near miss, so it is a ceiling that the casebook cannot reach.
- Every call, generalizers included, also carried the system line "You answer exactly in the format asked, with no other text."

The numbers are in `study.json` (`python3 run.py report`); every prompt, reply and score is under `runs/`.
