# Sweep: Haiku is rarely wrong on the borrowed tasks; one band of sizes stands out

> **Correction, 21 Dec 2026.** The [RESULTS.md](runs/2026-12-17-1806/RESULTS.md) of this run prints 89.6 as the share of answers that are not wrong. It counted the 3 timed-out calls as wrong answers while saying that failed calls were left out of the means. Left out, as the rule now is, the share is 92.5 (86 of 93 answered calls). The records of the run are unchanged, and RESULTS.md is kept as it was generated, so it still prints 89.6; the table below already listed the 3 timeouts apart from the answers.

Run 17 Dec 2026, 18:06 ET: [RESULTS.md](runs/2026-12-17-1806/RESULTS.md). 96 runs of Claude Haiku with no tools, one per task instance.

## Result

| Outcome | Runs |
|---|---|
| Correct | 64 |
| Unknown (declined to answer) | 22 |
| Wrong | 7 |
| Call timed out at 10 minutes | 3 |

- **Never wrong, mostly correct (13 sizes):** multiplication up to 30 digits, pattern counting at 48 letters, subset counting up to 18 integers, orderings up to 10 labels.
- **Never wrong, all abstained (4 sizes):** patterns of 384, 768 and 1536 letters; subsets of 21 integers. Orderings at 18 labels: 1 correct, 2 unknown, 1 timed out.
- **Sometimes wrong (6 sizes):** patterns of 96 letters (2 of 4) and 192 letters (1 of 4); orderings of 12, 14 and 16 labels (1 of 4 each); multiplication at 40 digits (1 of 4).

Wrong answers sit just below the size where abstaining starts, as GPT's round 2 found. Haiku's band is narrower and its wrong rate lower: no size is wrong more than half the time.

## What it means for the next trial

There is no "often wrong" task here for Haiku. The upward test (a forecast that should rise) depends on whether cold forecasts for the sometimes-wrong sizes sit below 25 to 50%. The next trial, [forecast-cells](../forecast-cells/PLAN.md), measures that.

## Against the predictions

| Prediction | Result |
|---|---|
| 10 to 20 wrong of 96 | Wrong: 7 |
| Multiplication has the most wrong answers | Wrong: 1, the fewest with subsets |
| Patterns: 0 wrong up to 192 letters; a wrong or cut-off answer at 768 or 1536 | Wrong on both: 3 wrong at 96 and 192; all abstained at 768 and 1536 |
| Subsets: correct at 10 and 12, unknown at 18 and 21, at most 2 wrong | Held, except 18 integers was correct 3 of 4 |
| Orderings: correct through 12; at most 3 wrong | 1 wrong at 12; 3 wrong in the family |
| At least 2 sizes reach 2 of 4 wrong; at least 8 sizes with 0 wrong and 3 or more correct | First part wrong (1 size); second held (13 sizes) |
| At least 3 runs end without an answer line | Not as stated: 0 lacked an answer line, 3 timed out |

## Limits

Four instances per size. Three orderings runs timed out and count as neither wrong nor correct. One model.
