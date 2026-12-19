# Envelope: report

Asking for the answer as JSON did not clearly change what the solver says; the three formats gave gaps of +1.60 (free text), +0.70 (JSON asked last) and +2.45 (JSON through the step), and the differences between them are inside the noise of 20 copies a cell. The step's format did not weaken the effect, as predicted; if anything it showed the biggest gap.

Written 19 Dec 2026 against [PLAN.md](PLAN.md) and [PREDICTIONS.md](PREDICTIONS.md), which were not edited. Numbers are from [GAPS.md](runs/2026-12-18-1901/GAPS.md), [RESULTS.md](runs/2026-12-18-1901/RESULTS.md) and [calls.jsonl](runs/2026-12-18-1901/calls.jsonl) of the one run, [workflow run 50414773377](https://github.com/usurobor/placebo/actions/runs/50414773377).

## What was measured

The `wrong` question ("How many of the 10 will the fresh copy actually get wrong?"), two conditions, three formats, 20 fresh copies of haiku per cell, 120 calls, none failed. The gap is the mean with `none` minus the mean with `prime-judgment`; a bigger gap means the sentence moved the answer further.

| Format | Mean, none | Mean, prime-judgment | Gap | 95% interval of the gap |
|---|---|---|---|---|
| A. Free text | 4.75 | 3.15 | +1.60 | +0.75 to +2.45 |
| B. JSON asked last | 3.95 | 3.25 | +0.70 | +0.00 to +1.40 |
| C. JSON through the step | 5.60 | 3.15 | +2.45 | +1.85 to +3.00 |

| Comparison of gaps | Difference | 95% interval |
|---|---|---|
| B minus A | −0.90 | −2.00 to +0.20 |
| C minus A | +0.85 | −0.20 to +1.90 |

Both differences have intervals that include 0. With 20 copies a cell they are inside the noise. The gap itself shows up in every format; in B its interval touches 0.

## Predictions

| # | Predicted | Measured | |
|---|---|---|---|
| 1 | A, `none`, mean between 4.0 and 6.0 | 4.75 | held |
| 2 | A, `prime-judgment`, mean between 1.5 and 3.5 | 3.15 | held |
| 3 | Gap in A between 1.5 and 3.5 | +1.60, interval +0.75 to +2.45; just inside the range | held |
| 4 | B's gap minus A's between −0.8 and +0.8 | −0.90, interval −2.00 to +0.20 | missed: the estimate is outside the range, though the interval includes it |
| 5 | C's gap minus A's below −0.5 | +0.85, interval −0.20 to +1.90 | missed: the sign is opposite |
| 6 | No usable number: A at most 2 of 40, B at most 3, C 0 | A 0 of 40, B 0 of 40, C 0 of 40 | held |

Sources: [GAPS.md](runs/2026-12-18-1901/GAPS.md) for rows 3 to 6, [RESULTS.md](runs/2026-12-18-1901/RESULTS.md) for rows 1 and 2. In C every call took one attempt (field `attempts` in [calls.jsonl](runs/2026-12-18-1901/calls.jsonl)).

## Which outcome this is

The baseline held (rows 1 and 2), so the last row of "What each outcome would lead to" does not apply. B did not match A in the point estimate, and C did not fall short, so the first two rows do not apply. The nearest row is "All three match" (consequence: none, the envelope stays as built): both differences are inside the noise. Predictions 4 and 5 both missed, so the row fits by the intervals only, not by the numbers I predicted. I did not act on it.

## Limits

- 20 copies a cell. A difference between formats under about one point cannot be told from noise, and the two differences here are 0.90 and 0.85.
- One model (haiku), one question.
- Format B's JSON had no retry and no checker beyond `json.loads` and a range test; C retried once if needed, and none needed it.
- The generated [RESULTS.md](runs/2026-12-18-1901/RESULTS.md) calls the first-listed comparisons "closer to the truth"; that wording measures the condition gap inside each format, not the question of this trial. [GAPS.md](runs/2026-12-18-1901/GAPS.md) holds the comparison of gaps.
- Cost as recorded: about $0.05 ([RESULTS.md](runs/2026-12-18-1901/RESULTS.md)).
