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
