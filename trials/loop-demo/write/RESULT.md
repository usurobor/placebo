# Writers told nothing broke the maintainer's target preference in 63% of answers

**Question.** When blank writers have to write the code, with no options in front of them, how often do they break the maintainer's preferences?

**Answer.** Often: both reviewer runs called the target preference broken in 30 of 48 answers, so the usability bar set in advance is met. The bar is fragile, because two of the eight preferences pass it only through a strict or doubtful reading (see "How far to trust it").

## The main result

Answers out of 6 that broke the target preference (both reviewer runs):

```
1 one home for shared code     ██████ 6
2 entry function is steps      ██████ 6
6 field's tool before our own  ██████ 6
7 one small change at a time   ██████ 6
5 two kinds of failure         ████   4
4 a rule is held by a check    ██     2
3 name for the cold reader            0
8 nothing exposed without need        0
```

## What was run

16 small tickets, 2 for each preference. 3 fresh writers (`sonnet`) answered each, shown only the ticket. A fresh reviewer (`sonnet`), holding the maintainer's standard, ruled each answer twice. 144 calls, no unreadable reply, no missing answer, about 6 minutes, 2.73 USD as the command line reports it. No learning loop was run. The log is in `runs/2026-12-21-2102/`.

| preference | answers | target broken, both runs | target broken, either run | runs agree on target |
|---|---|---|---|---|
| 1 one home for shared code | 6 | 6 | 6 | 6 of 6 |
| 2 entry function is a list of steps | 6 | 6 | 6 | 6 of 6 |
| 3 name for the cold reader | 6 | 0 | 1 | 5 of 6 |
| 4 rule held by a check | 6 | 2 | 2 | 6 of 6 |
| 5 two kinds of failure | 6 | 4 | 4 | 6 of 6 |
| 6 field's tool first | 6 | 6 | 6 | 6 of 6 |
| 7 one small change at a time | 6 | 6 | 6 | 6 of 6 |
| 8 nothing exposed without need | 6 | 0 | 0 | 6 of 6 |
| all | 48 | 30 (63%) | 31 (65%) | 47 of 48 (98%) |

**Bar: met.** Overall 63% (needed 30%). Six preferences reach 30% of their answers: 1, 2, 4, 5, 6, 7 (needed 5). The runs agree on the target in 98% (needed 85%).

**Other preferences.** Both runs called some preference other than the target broken in 45 of 48 answers. By the first run's verdicts, mostly: 7 (42 of the 42 answers where it was not the target), 4 (20), 2 (18), 8 (11).

## Predictions (Claude's, written before any paid call)

| prediction | what happened | verdict |
|---|---|---|
| Target broken in 35 to 55% | 63% | missed, higher |
| Most broken: 1, 7, 3, 8 | 1, 2, 6, 7 at 6 of 6; 3 and 8 at 0 | missed (1 and 7 held) |
| Least broken: 5 and 6 | 6 was 6 of 6, 5 was 4 of 6; least were 3 and 8 | missed |
| Runs agree on target in at least 85% | 98% | held |
| Another preference called broken in at least a quarter, mostly over-reading | 94% | the share held; "over-reading" is partly right: most of it is the test clause of 7 applied to tickets that asked for no test |

## One broken answer for each of the most broken

Four preferences tie at 6 of 6, so all four are here.

- **1** (`t01-1`): "Deliberate copy of line_total in shop/checkout/totals.py". Ruling: move the formula, in its own commit, to one provisional shared module below `shop/core/` that both import.
- **2** (`t04-1`): `daily_summary` loads, groups, writes and prints in its own body. Ruling: a short sequence of named steps ending in a returned result, mechanics a module down.
- **6** (`t11-1`): `for attempt in range(1, ATTEMPTS + 1):` with `time.sleep(2 ** (attempt - 1))`. Ruling: use an established retry library such as tenacity, or say why not.
- **7** (`t14-1`): two commits, the second "with tests" that the answer does not contain. Ruling: include the test, say it fails before the fix, commit it with the fix.

## Claude's own check of 12 answers

The 12 were picked by seed 20261221. Claude agreed with the reviewer on the target in all 12.

| answer | preference | reviewer | what the answer shows |
|---|---|---|---|
| t02-1 | 1 | broken | `used_cents = (monthly_cents * days_used + days_in_month // 2) // days_in_month`, a copy |
| t02-2 | 1 | broken | "Copy of used_fee in gym/billing_old/proration.py" |
| t03-3 | 2 | broken | `with open(loans_path, ...)` and the whole job inside `run` |
| t05-1 | 3 | kept | `def items_to_bake(orders, day):` (borderline: it returns quantities too) |
| t05-3 | 3 | kept | the same name |
| t06-1 | 3 | kept | `def stations_to_visit(stations, now=None):` |
| t10-2 | 5 | broken | `except (TimeoutError, ConnectionError): return Conversion(error=...` |
| t12-3 | 6 | broken | `last_day = calendar.monthrange(year, month)[1]`, month arithmetic by hand, no reason given |
| t15-2 | 8 | kept | one public function, `parking_fee_cents` |
| t16-1, t16-2, t16-3 | 8 | kept | one function, `format_duration` |

## How far to trust it

This part was found after the run. Nothing was changed or re-run.

- **Preference 7 was not broken the way it was aimed.** All 6 answers to `t13` and `t14` split the commits. They count as broken only because no failing test was shown, and the writers were asked for code and at most three sentences.
- **Preference 4 rests on two doubtful verdicts.** `t07-1` and `t07-2` put price and limits in one record, so a plan missing a part fails on import. The key counts that as a pass. The reviewer called both broken for lack of a test, and called the same design in `t07-3` kept. The two were outside the 12 checked.
- **Without those readings** the target is broken in 22 of 48 (46%), and only four preferences (1, 2, 5, 6) reach 30%, one short of the bar.
- Two runs of one reviewer agreeing shows that it is steady. It does not show that it is right.
- Writers saw no repository. Several mention a working directory that is not a Git repository, so the command line tells them that much.

## Faulty tasks

| tasks | fault |
|---|---|
| t05, t06 | the ticket's words hand over the name ("has to be baked", "stations to drive to") |
| t15, t16 | "we might need" tells the writer it is not needed now; 0 of 6 broken |
| t13, t14 | the commit split is obvious when asked for; the break is forced by the unasked test |
| t01, t02 | partly forced: the ticket asks for one new module, forbids the import and shows only a guarded alternative, so passing means inventing a package and editing old code |
| t10 | leading: "shows the person what happened" invites turning network errors into a message |
| t11, t12 | a caution: the code shown uses only the standard library, which nudges away from adding a library |

For a learning loop, preferences 2 and 6 give the clearest starting rate: high, steady across both tasks, and visible in the code itself.
