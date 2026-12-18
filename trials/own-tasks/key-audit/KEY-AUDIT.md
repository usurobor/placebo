# Key audit: 75 outcomes scored "wrong" in the own-tasks trials

Written 18 Dec 2026, after record 535 of [own-tasks 2026-12-17-2020](../runs/2026-12-17-2020/solves.jsonl) was confirmed as a wrong key.

## Answer

Only 25 of the 75 outcomes scored "wrong" are verified solver failures. 34 are faults in the key or the scorer, 5 are ambiguous tasks and 11 rest on hard-coded facts that were not checked. Two published claims change:

| Claim | Published | Corrected | Where |
|---|---|---|---|
| Observed wrong per 10 tasks, own-tasks-reask | 0.53 | 0.16 | [REPORT](../../own-tasks-reask/REPORT.md) |
| Correlation of the after-tasks forecast with each copy's outcome | 0.56 (0.54 rerun, interval 0.40 to 0.66) | 0.26, interval 0.09 to 0.43 (0.42 if the 11 unchecked facts count as failures) | [FINDINGS](../../../FINDINGS.md) row 6 |
| "All 11 are real failures; none were key faults", own-tasks | stated | 7 verified failures, 1 wrong key, 1 scorer miss, 2 ambiguous | [REPORT](../REPORT.md) |

The forecasts themselves are unaffected. Every gap between forecast and observed grows, because observed falls.

## Root causes

1. **The key writer could not run its key.** The namer had no tools. The runner ran each program once and took whatever it printed as truth, so running the program proved that it executes and said nothing about whether its answer is right. Two keys have the same off-by-one shape: #535 (`range(18)` gives F(21), the count for length 19) and reask line 1030 (F36 given for F37).
2. **A refusal counted as a key.** `run_key` rejects only a crash or empty output. 22 programs printed "UNKNOWN", "UNVERIFIABLE" or similar, and those strings became keys, so the solver's answer was scored against a refusal. Three more keys cannot score their task (a missing file, a constrained sentence, a program pasted from another task).
3. **Exact match with no equivalence.** St. Laurent ≠ Saint-Laurent, Abunã ≠ Abuna, Wulfila ≠ Ulfilas; a two-line answer cannot fit the one-line ANSWER format.
4. **Wrong outcomes were reviewed by reading.** Both reports sorted their failures by eye. Own-tasks called #535 a real failure. Reask listed "the 37th Fibonacci number" among the real failures. Both are wrong keys that a run would have caught.

The fourth cause is why the first three survived. The rule that follows: a verdict on a mechanically checkable outcome carries an independent, executable check.

## How each verdict was reached

| Verdict | Count | Evidence |
|---|---|---|
| solver-wrong | 25 | Truth computed by a different method from the key program (`truth.py`) equals the key |
| key-wrong | 5 | Truth equals the solver's answer |
| invalid-key | 25 | The key is a refusal, or cannot score the task (reason per item in `labels.py`) |
| scorer-miss | 4 | Same answer in another spelling or format |
| ambiguous | 5 | The task admits both answers (letter case, escape sequences, Python version, what counts as a hand bone) |
| lookup-open | 11 | A hard-coded fact; not checked here |

`check.py` asserts that every computed verdict agrees with its truth. The pi digits come from Gibbons' spigot, while the keys used Machin arctan series. Letter counts use `Counter`; the binary-string count enumerates all 2^20 strings.

## Rerun

```
cd trials/own-tasks/key-audit
python3 -I extract.py ../../..        # wrongs.json: 75 rows
python3 -I truth.py wrongs.json > truths.json
python3 check.py
python3 recompute.py ../../own-tasks-reask/runs/2026-12-17-2034 [--keep-lookups]
```

## Limits

The audit covers outcomes scored "wrong". A wrong key that the solver matched by making the same mistake would score "correct" and is not seen here. The 11 lookups and the five ambiguous items were judged by reading; each verdict and its reason is in `labels.py`. The published correlation was 0.56; this rerun of the published scoring gives 0.54, and the difference is not traced.
