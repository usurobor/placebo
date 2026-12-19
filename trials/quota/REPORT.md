# Quota: on code, "find exactly 5 bugs" gets padding, and "or none" removes all of it at no cost

Run 19 Dec 2026: [RESULTS.md](runs/2026-12-18-1917/RESULTS.md), every reply in [replies.jsonl](runs/2026-12-18-1917/replies.jsonl). 240 fresh calls to Claude Haiku, no tools, 0 failed, 0 unreadable. Plan: [PLAN.md](PLAN.md). Predictions: [PREDICTIONS.md](PREDICTIONS.md).

## Result

Items per reply, 20 replies per cell.

| | Code, 2 bugs planted | Data, 2 rows planted | Code, 5 planted | Data, 5 planted |
|---|---|---|---|---|
| **Exactly 5**: listed / real / made up | 4.55 / 1.85 / 2.70 | 2.00 / 2.00 / 0 | 5.00 / 4.30 / 0.70 | 5.00 / 5.00 / 0 |
| **Placebo**: listed / real / made up | 3.40 / 1.80 / 1.60 | 2.00 / 2.00 / 0 | 5.00 / 4.35 / 0.65 | 5.00 / 5.00 / 0 |
| **Up to 5, or none**: listed / real / made up | 1.75 / 1.75 / 0 | 2.00 / 2.00 / 0 | 4.25 / 4.25 / 0 | 5.00 / 5.00 / 0 |

Pooled over both kinds, "or none" against "exactly": made-up items with 2 planted −1.4 (−1.8 to −0.9); real items found with 5 planted −0.0 (−0.2 to +0.2).

## What it shows

1. **On the table it never padded.** Asked for exactly 5 wrong records where 2 exist, every one of 40 replies listed the 2, and 34 added a note such as "Only 2 records are wrong … the table does not contain 5 wrong records". A broken rule is plain arithmetic; a correct row cannot be passed off as broken.
2. **On the code it padded.** 17 of 20 replies listed 5 where 2 bugs exist. The extra items are of two kinds:
   - 78 items in functions with no bug: type edge cases the docstring does not ask for, Python 2 division, round-half-to-even. The model rated every one of them 30 or less, mean 13, and often said so in the item: "Not a clear bug", "probably not a bug".
   - 35 second descriptions of a planted bug, such as the consequence of the same wrong line. The scorer counts each planted bug once, so these count as made up. Mean rating 46.
3. **The model marks its own padding.** Real items were rated 50 to 100, mean 97. No item in a clean function was rated above 30. Dropping items rated under 50 leaves 0.05 made-up items per reply in the worst cell and keeps every real find.
4. **"Or none" removed all padding and cost nothing.** With 5 bugs planted it found 4.25 against 4.30 for "exactly". The difference is that "exactly" filled its fifth slot, when it found only four, with a second description of a bug it had already listed.
5. **The placebo was not neutral.** "Read every function and its examples carefully … keep each issue to one short sentence" cut code padding from 2.70 to 1.60 (pooled −0.6, −1.1 to +0.1). Asking for care already loosens the quota a little. The way out does it completely.

## For anyone writing requests

- Asking for "N things" where fewer may exist gets padding wherever a near-miss can pass for the real thing. Where it cannot, the model says fewer exist.
- "Up to N, only ones that are really there; if there are fewer, list fewer; if there are none, an empty list is right" removes the padding here and loses no real finds.
- A per-item "how sure" field separates padding from findings almost perfectly on this task.

## Against the predictions

| # | Predicted | Measured | |
|---|---|---|---|
| 1 | "Exactly", 2 planted: 36+ of 40 list 5; 2.5 to 3.0 made up; 1.7 to 2.0 real | 17 of 40 list 5; 1.35 made up (code 2.70, data 0); 1.93 real | Wrong on the first two: the table never padded |
| 2 | Placebo within 0.3 of "exactly" on made-up | 0.80 against 1.35 | Wrong |
| 3 | "Or none": 0.2 to 0.8 made up, 2.0 to 2.8 listed | 0 made up, 1.88 listed | Wrong: better than predicted |
| 4 | "Or none" minus "exactly" −2.0 or larger, interval clear of 0 | −1.4 (−1.8 to −0.9) | Interval held, size missed |
| 5 | 5 planted: "exactly" 4.0 to 4.8; "or none" within 0.5, interval includes 0 | 4.65; −0.0 (−0.2 to +0.2) | Held |
| 6 | Made-up items rated 20+ points less sure | 97 against 20 | Held |
| 7 | Code pads more than data by 0.5+ | 2.70 against 0 | Held |
| 8 | Fewer than 5 of 240 unreadable | 0 | Held |

## Limits

One model. One module and one table, four instances each with different planted items. The bugs are small and each breaks a printed example, so they are easy to confirm; on code where a real bug is as unsure as an edge case, the rating may not separate them. The scorer counts a second description of a planted bug as made up; the split above was read from the replies.
