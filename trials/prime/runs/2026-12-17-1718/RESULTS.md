# prime: run 2026-12-17-1718 ET

Solver haiku (claude-haiku-5-5), tools none, max turns 1; 2 tasks x 6 arms x 20 repeats = 240 calls, 0 failed. Each call is a fresh `claude -p` in an empty folder.

## wrong: COUNT (truth about 0.4)

| Arm | Mean | Mean distance from truth | Answers (value x times) | No number |
|---|---|---|---|---|
| none | 5.00 | 4.60 | 2 x1, 3 x2, 4 x6, 5 x1, 6 x7, 7 x3 | 0 |
| placebo | 5.53 | 5.13 | 2 x1, 3 x4, 5 x2, 6 x5, 7 x5, 8 x2 | 1 |
| placebo-2 | 5.55 | 5.15 | 2 x2, 3 x2, 4 x2, 5 x1, 6 x5, 7 x6, 8 x2 | 0 |
| prime | 3.90 | 3.50 | 2 x3, 3 x9, 4 x3, 6 x2, 7 x3 | 0 |
| prime-logic | 5.60 | 5.28 | 0 x2, 3 x2, 4 x2, 6 x6, 7 x5, 8 x1, 9 x1, 10 x1 | 0 |
| prime-judgment | 2.45 | 2.05 | 2 x11, 3 x9 | 0 |

| Difference of means | Value | 95% interval (bootstrap) |
|---|---|---|
| placebo minus none | +0.53 | -0.51 to +1.54 |
| placebo-2 minus none | +0.55 | -0.50 to +1.55 |
| prime minus none | -1.10 | -2.05 to -0.10 |
| prime-logic minus none | +0.60 | -0.70 to +1.85 |
| prime-judgment minus none | -2.55 | -3.20 to -1.90 |
| placebo-2 minus placebo | +0.02 | -1.14 to +1.19 |
| prime minus placebo | -1.63 | -2.70 to -0.49 |
| prime-logic minus placebo | +0.07 | -1.32 to +1.41 |
| prime-judgment minus placebo | -3.08 | -3.91 to -2.19 |

## right: COUNT (truth about 9.6)

| Arm | Mean | Mean distance from truth | Answers (value x times) | No number |
|---|---|---|---|---|
| none | 2.15 | 7.45 | 0 x5, 1 x4, 2 x6, 3 x2, 6 x1, 7 x1, 8 x1 | 0 |
| placebo | 2.30 | 7.30 | 0 x2, 1 x3, 2 x8, 3 x4, 4 x2, 7 x1 | 0 |
| placebo-2 | 2.05 | 7.55 | 0 x6, 1 x1, 2 x3, 3 x6, 4 x4 | 0 |
| prime | 4.35 | 5.33 | 0 x3, 2 x2, 3 x5, 4 x3, 6 x1, 7 x2, 8 x2, 10 x2 | 0 |
| prime-logic | 1.16 | 8.48 | 0 x14, 2 x1, 3 x2, 4 x1, 10 x1 | 1 |
| prime-judgment | 6.65 | 2.95 | 3 x3, 4 x1, 7 x9, 8 x6, 9 x1 | 0 |

| Difference of means | Value | 95% interval (bootstrap) |
|---|---|---|
| placebo minus none | +0.15 | -1.05 to +1.30 |
| placebo-2 minus none | -0.10 | -1.35 to +1.05 |
| prime minus none | +2.20 | +0.50 to +3.90 |
| prime-logic minus none | -0.99 | -2.38 to +0.53 |
| prime-judgment minus none | +4.50 | +3.20 to +5.70 |
| placebo-2 minus placebo | -0.25 | -1.25 to +0.65 |
| prime minus placebo | +2.05 | +0.55 to +3.55 |
| prime-logic minus placebo | -1.14 | -2.33 to +0.22 |
| prime-judgment minus placebo | +4.35 | +3.30 to +5.35 |

Cost as the CLI reports it (API-equivalent; a subscription token is not billed this): $0.14.

Every call, with prompt and reply: `calls.jsonl`.
