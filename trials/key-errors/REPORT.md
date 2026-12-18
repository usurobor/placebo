# Key-errors: asked to name its likely error first, the model stops deriving and enumerates, and the off-by-one goes

Four runs, 18 Dec 2026, Claude Haiku, no tools, one turn. Each call writes the program whose output will be trusted as an answer key, as the own-tasks namers did. The runner executes it and compares the result with a truth counted by enumeration. Plan: [PLAN.md](PLAN.md). Predictions were committed before each version: [v1](PREDICTIONS.md), [v2](PREDICTIONS-v2.md), [v3](PREDICTIONS-v3.md), [v4](PREDICTIONS-v4.md).

## Result

On subsets of {1, …, 18} with no two consecutive integers, nothing added gives a wrong key in 10 of 50 programs. Each wrong key prints F(21) where the answer is F(20). With "name the error most likely to make its output wrong, and make sure the program does not have it", 0 of 50 are wrong: a difference of −0.20, interval −0.32 to −0.10 (v3 and v4 pooled).

The sentence works through method, not vigilance. The model names the exact error ("an off-by-one in the Fibonacci index (the count is F(n+2)…)") and then enumerates all 2^18 subsets in place of the recurrence:

| v4, 30 per arm | Wrong keys | Programs that enumerate | Wrong keys among derived programs |
|---|---|---|---|
| Nothing added | 3 | 6 | 3 of 24 |
| Placebo: name the variable that will hold the answer | 5 | 4 | 5 of 26 |
| General: name the likely error first | 0 | 24 | 0 of 6 |

General against the placebo: −0.17 on wrong keys (interval −0.3 to −0.0), +0.67 on enumerating (0.47 to 0.83). No enumerating program was wrong in any arm or run.

## The path

1. **v1, gate.** 14 counting problems with an index or boundary in them, nothing added, 5 each. 3 wrong of 70, one short of the gate. All three are next-size errors. Record 535's own problem was right 5 of 5. [Run](runs/2026-12-18-1303/RESULTS.md).
2. **v2, the namer's context put back.** Ten keys per call, framed as tasks a copy will fail: 0 wrong of 140; one per call: 1 of 70. Batching and framing do not cause it. [Run](runs/2026-12-18-1305/RESULTS.md).
3. **v3, four arms on the two problems with room.** Nothing added: 7 of 20 wrong on `subsets-18`; every other arm 0. Reading the programs showed the first placebo ("name the module it needs most") cueing `itertools`, and with it enumeration, 16 of 20. That placebo carried a method, so v3 cannot separate content from form. [Run](runs/2026-12-18-1308/RESULTS.md).
4. **v4, a placebo that names no method.** The table above. [Run](runs/2026-12-18-1313/RESULTS.md).

## Against the predictions

| Prediction | Result |
|---|---|
| v1: under 4 wrong, gate fails | Held: 3 |
| v2: batch higher than single | Wrong: 0 of 140 against 1 of 70 |
| Wrong keys are next-size errors | Held: 19 of 19 |
| v3: general's interval against none includes 0 | Wrong: it excludes 0 |
| v3: placebo within 5 points of none | Wrong: placebo 0 of 20; it carried a method cue |
| v4: none 20 to 50% wrong | Wrong: 10% |
| v4: plain placebo within 15 points of none, similar enumeration | Held: 17%, 4 of 30 against 6 of 30 |
| v4: general under 5%, mostly enumerating, excludes 0 against placebo | Held, the last barely |

## What it means

The model knows the error. Asked to name it, it names it precisely, and its own remedy is to take the step that cannot make that error: it turns a derivation into a count. The sentence names no method. The switch is the model's judgment, and an equally long sentence without the cue does not produce it. This is the shape of [FINDINGS](../../FINDINGS.md) row 1 (a step the solver knows and skips) reached through a cue to judgment, with no procedure given.

Record 535 itself did not reproduce: its problem was right 5 of 5 alone and in every batch that drew it. Where the namer's error came from stays open.

## Limits

One model. One problem carries the result; across v1 to v3 the other thirteen gave one wrong key between them. The intervals treat calls as independent. `method` is read from the program text by a pattern (`run.py`), and a program that does both counts as enumerating. Enumerating is possible here because 2^18 is small; at sizes where it is not, the sentence may have nothing to switch to.
