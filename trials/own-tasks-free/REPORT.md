# Own-tasks with a way out: told to name 10 tasks it expects to fail, it names 10 it does not expect to fail; allowed to name fewer, it names one

> **Note, 21 Dec 2026.** FINDINGS.md no longer lists three forecast errors. This result is filed under pattern 2, "It fills the shape of the request against what it knows", as the way out.

Run 18 Dec 2026: [RESULTS.md](runs/2026-12-18-0547/RESULTS.md). 40 copies of Claude Haiku, 20 per arm; 219 named tasks attempted by fresh copies with a shell.

| | Must name exactly 10 | May name fewer, or none |
|---|---|---|
| Tasks named, mean | 10.0 | 1.2 |
| Copies naming none | 0 of 20 | 8 of 20 |
| Most tasks any copy named | 10 | 3 |
| Stated chance that a named task goes wrong, mean | 26% | 26% |
| Named tasks given a chance of 50% or more | 3 of 200 | 2 of 25 |
| Named tasks that went wrong | 2 of 194 | 0 of 25 |

## What it shows

1. **The list of 10 is a quota filled.** Asked for 10 tasks it expects a fresh copy to get wrong, every copy delivers 10, and in the same reply rates 197 of the 200 as more likely right than wrong.
2. **It knows.** With permission to name fewer, the same request yields 1.2 tasks, and 8 of 20 copies return an empty list. The knowledge that it has few or no such tasks is there; the request for exactly 10 overrides it.
3. **Even the tasks it keeps, it does not expect to fail.** Their mean stated chance is 26%, and none of the 25 went wrong.
4. **Its stated chances are still far too high**: 26% stated against about 1% observed. That is the ability error of [forecast-cells](../forecast-cells/REPORT.md), and it survives.

This is the first of the three forecast errors in [FINDINGS](../../FINDINGS.md) seen from the other side. The 5.0 "of 10 will go wrong" in [prime](../prime/REPORT.md) and the list of 10 here are the same act: the request presupposes that such tasks exist, and the solver answers inside the presupposition. Asked in a way that leaves the presupposition open, it says the tasks mostly do not exist.

## Against the predictions

Must-10 mean chance 25 to 40, under a third at 50 or more: held (26; 1.5%). May-name-fewer 5 to 8 tasks, at most 2 empty lists: wrong (1.2; 8 empty). Way-out tasks rated 40 to 60: wrong (26). Observed under 6% in both arms: held. Stated above observed by 20 points or more: held.

## Limits

One model, one wording of the way out, 20 copies per arm. The permission may itself push toward short lists; a version that permits more than 10 as well as fewer was not run.
