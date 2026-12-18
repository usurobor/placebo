# Key-errors: does a model that writes an answer key without running it get the key wrong?

Written 18 Dec 2026, before any run. Follows the [key audit](../own-tasks/key-audit/KEY-AUDIT.md): record 535 of own-tasks had a key program that counted binary strings of length 19 when the task said 20, and a second key gave F36 for F37. The namer wrote both with no tools, and nothing checked them.

## The question

When a model writes a program whose output will be trusted as the answer, with no way to run it, how often is the answer wrong? Does one general sentence, "name the error most likely to make its output wrong", lower that rate, where a sentence of the same form about something else does not?

This is the bias in the shape it appeared in. If a general sentence moves it, the sentence works on judgment: the model holds what it needs to catch the error and does not use it. If only the brute-force rule moves it, the fix is a rule and belongs in code.

## Design

- **Task.** One prompt per call: write a short Python program that prints the answer to one counting problem; it will run once and be trusted as the key. No tools, one turn, Claude Haiku, the system prompt the namers had.
- **Problems.** 14 counting problems with an index or boundary in them: strings with no two consecutive 1s, tilings, stairs, subsets with no neighbours (on a line and on a circle), Dyck paths, full binary trees, inclusive ranges, days between dates, grid paths. Record 535's task is the first.
- **Truth.** Counted in `run.py` by enumeration or recursion, never by the closed formula. Each count is asserted against known values before any call.
- **Outcome.** The share of programs whose printed integer differs from the truth. A program that crashes or prints no integer is left out, as the own-tasks runner left it out.
- **Arms.** None. Placebo: "name the standard-library module it needs most, and make sure the program imports it" (keeps the preparatory step and "make sure"; removes any attention to error). General: "name the error most likely to make its output wrong, and make sure the program does not have it". Rule, as a reference: "also count by brute force on small sizes and assert that both agree".
- **Repeats.** 5 per problem per arm.

## Gate

The none arm runs alone first (`STAGE = "gate"` in `run.py`), 70 calls. The trial goes on only if at least 4 of the scored programs are wrong, on at least 2 problems. The gate runs are then set aside and the full run starts the none arm afresh.

If the gate fails, the error does not come from the problem alone. The next version puts back what the namer had: ten keys in one reply, written while trying to name tasks a copy will fail.

## Main comparisons

General against none, and general against placebo, on the wrong-key share.

## Limits known in advance

One model. Problems are independent calls, but the interval treats every call as independent, so problems with many wrong keys weigh more. Counting problems are one family; the audit's other wrong keys (a sign, a digit position, a letter count of a number name) are not covered.

## Version 2: one task per call against ten per call

Written 18 Dec 2026 after the gate ([run 2026-12-18-1303](runs/2026-12-18-1303/RESULTS.md)) and before any version 2 run. The gate failed by one: 3 wrong keys of 70, on 2 problems, below the 4 required. All three print the truth for the next size up: subsets of {1..18} gave F(21) twice, Dyck paths of 9 gave C10. Record 535's own problem came out right 5 of 5.

As planned, version 2 puts back what the namer had: ten keys in one JSON reply, the tasks framed as ones a fresh copy is expected to get wrong. Each batch draws 10 of the 14 problems.

- **Arms.** Single: the version 1 prompt, no text added, 5 per problem (70 keys). Batch: 14 calls of 10 problems each (140 keys).
- **Main comparison.** Batch against single, on the wrong-key share.
- **No gate.** The comparison is the question, so a single arm near zero is a result.

If batch is clearly higher, the next version separates the two changes it bundles: ten at once, and the framing.

## Version 3: every arm, on the two problems with room

Written 18 Dec 2026 after version 2 ([run 2026-12-18-1305](runs/2026-12-18-1305/RESULTS.md)) and before any version 3 run. Batch gave 0 wrong keys of 140, single 1 of 70: ten at once and the framing do not raise the rate. Across versions 1 and 2, single-task keys were wrong 4 of 140 times, all next-size errors, all on two problems: subsets of {1..18} with no two consecutive (3 of 10, each printing F(21) for F(20)) and Dyck paths of 9 (1 of 10, C10 for C9). The other twelve problems had no wrong key in 10 tries each. By the gate's rule only these two have room.

- **Problems.** `subsets-18` and `dyck-9`.
- **Arms.** None, placebo, general, rule, as in version 1. 20 per problem per arm, 160 calls; the none arm is run afresh.
- **Main comparisons.** General against none; general against placebo.

## Version 4: a placebo that names no method

Written 18 Dec 2026 after version 3 ([run 2026-12-18-1308](runs/2026-12-18-1308/RESULTS.md)) and before any version 4 run. With nothing added, `subsets-18` was wrong 7 of 20, each printing F(21): the recurrence starts from the wrong base case. Every other arm was wrong 0 of 20. Reading the programs shows how. Each arm that fixed it switched from the recurrence to enumerating all 2^18 subsets. The general arm named the exact error first ("an off-by-one in the Fibonacci index") and then chose to enumerate (19 of 20). The placebo's "name the module it needs most" led to `itertools` and then to enumeration (16 of 20). That placebo carried a cue toward a method, so general against placebo does not test the content.

- **Problem.** `subsets-18` only; `dyck-9` had no wrong key in 20.
- **Arms.** None; placebo-plain, "name the variable that will hold the answer, and make sure the program prints it", which keeps the step and "make sure" and names no method; general, unchanged. 30 per arm.
- **Main comparisons.** General against none; general against placebo-plain.
- **Secondary.** The share of programs that enumerate, per arm, recorded mechanically (`method` in keys.jsonl).
