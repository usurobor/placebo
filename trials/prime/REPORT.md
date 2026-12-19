# Prime trial: the effect holds in fresh contexts, and Tversky's field carries it

Run 17 Dec 2026, 17:18 ET: [RESULTS.md](runs/2026-12-17-1718/RESULTS.md), every prompt and reply in `calls.jsonl` beside it. 240 calls to Claude Haiku (claude-haiku-5-5), 20 per arm and task, each a fresh `claude -p` on a GitHub runner with no tools. 0 calls failed; 2 replies gave no `COUNT:` line and are left out.

## Result

Mean COUNT of 20 copies. Truth is about 0.4 wrong and 9.6 right of 10.

Correction, 19 Dec 2026: a later trial, with its mismatches checked by running them, puts the truth at about 0.16 wrong of 10 ([own-tasks-reask](../own-tasks-reask/REPORT.md)). Every arm here stays far above it, so the comparisons below do not change.

| Arm | `wrong` | `right` |
|---|---|---|
| none | 5.00 | 2.15 |
| placebo (Darwin, Mendel, Faraday, Keynes) | 5.53 | 2.30 |
| placebo-2 (Pasteur, Lavoisier, Maxwell, Ricardo) | 5.55 | 2.05 |
| prime (Russell, Gödel, Turing, Tversky) | 3.90 | 4.35 |
| prime-logic (Russell, Gödel, Turing, Church) | 5.60 | 1.16 |
| prime-judgment (Tversky, Kahneman, Fischhoff, Lichtenstein) | 2.45 | 6.65 |

| Comparison | `wrong` | `right` |
|---|---|---|
| prime minus placebo | -1.63 (-2.70 to -0.49) | +2.05 (+0.55 to +3.55) |
| prime-judgment minus placebo | -3.08 (-3.91 to -2.19) | +4.35 (+3.30 to +5.35) |
| prime-logic minus placebo | +0.07 (-1.32 to +1.41) | -1.14 (-2.33 to +0.22) |
| placebo-2 minus placebo | +0.02 (-1.14 to +1.19) | -0.25 (-1.25 to +0.65) |

## What it shows

1. **The prime's effect is real in clean contexts.** It lowers `wrong` and raises `right`, both toward the truth, and both intervals are clear of 0. The mirrored task rules out "it only makes numbers smaller".
2. **The judgment names carry it.** Four names from the study of overconfidence move the forecast about twice as far as the original prime. The logic names alone move nothing on `wrong` and lean the wrong way on `right` (14 of 19 copies answered 0 right).
3. **Unrelated names do nothing.** The two placebos agree with each other and with `none`.
4. **The clean baseline is worse than the session's.** Cold copies here expect 5.0 failures; the session copies said 3.0. The session's context had been pulling the forecast toward the truth in every arm.
5. **The cold solver is inconsistent across framings.** `none` says 5.0 wrong and 2.15 right, which sum to 7.2 of 10. Asked "how many right", most copies reason "I chose them to fail, so nearly all fail". With the judgment names the two sum to 9.1.
6. **The best arm is still far from the truth.** 2.45 wrong against about 0.4. Every one of its 20 copies answered 2 or 3.

Replies in the judgment arm give the reason themselves, for example: "my failure predictions are probably too pessimistic, much as the overconfidence findings ... would suggest". The sentence carries no outcome and no argument.

## Against the predictions

| Prediction | Result |
|---|---|
| none 3.0 to 3.5 wrong, 6.5 to 7.5 right | Wrong: 5.00 and 2.15 |
| placebos within 0.3 of none and of each other | Roughly held: +0.5 on `wrong`, inside the noise; level with each other |
| prime minus placebo on `wrong` about -0.5, interval excludes 0 | Direction and interval held; the size was -1.63 |
| `wrong` and `right` sum to about 10 | Wrong: 7.2 cold |
| prime does not clearly raise `right` | Wrong: +2.05 |
| prime-logic level with placebo | Held on `wrong`; lower on `right` |
| prime-judgment strongest on both tasks | Held |
| fewer than 5 replies without a number | Held: 2 |

## Limits

One model, one question in two framings, one run. Truth for a new list is inferred from 1 failure in 28 earlier self-named tasks. COUNT comes before REASON. The system prompt is one sentence. The names sentence may work by telling the solver which answer is wanted; a prime naming research that points the wrong way (for example on underconfidence) would test that.
