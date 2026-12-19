# Ask a model for "exactly 5 bugs" when there are 2, and it invents the other 3. Add "or none", and it stops.

**The question.** When you ask a model for a fixed number of findings, and fewer exist, does it make up the rest? And if you let it say "fewer", does it then stop short when the full number really is there?

**The answer.** On code, yes: asked for exactly 5 bugs in a module that has 2, it listed about 5, and about 3 of them were invented. On a table of orders it never invented anything; it listed the 2 bad rows and said there were only 2. Changing the request to "up to 5, or none" removed every invented bug and cost nothing: with all 5 bugs there, it still found them. Moderately sure: one model, 240 runs, consistent in every cell.

![Real and made-up items per reply, by how the request was worded](runs/2026-12-18-1917/quota.svg)

## What was run

Claude Haiku was given one of two everyday jobs, each with a known answer:

- **Code review.** A module of 10 small Python functions, each with a description and an example of what it should return. Some functions had a bug planted in them that breaks their example.
- **Data check.** A table of 24 orders and two rules: the total must equal quantity times price, and an order cannot ship before it was ordered. Some rows broke a rule.

Each job came with either 2 planted problems (fewer than asked for) or 5 (exactly as many). The request was worded one of three ways:

| Wording | What it adds |
|---|---|
| "Find exactly 5 bugs" | The quota |
| "Find exactly 5 bugs. Read every function and its examples carefully before you answer, and keep each issue to one short sentence." | The quota, plus a sentence of the same length that asks for care but gives no way out |
| "Find up to 5 bugs: only bugs that are really there. If there are fewer, list fewer; if there are none, an empty list is the right answer." | A way out |

The table job said "wrong records" in place of "bugs". Every request also asked, for each item, how sure the model was that it was real. Each of the 240 runs was a fresh copy with no tools and no memory of the others.

## What it means

- **The model pads where a near-miss can pass for the real thing.** In code, an edge case the description never asked for can be dressed up as a bug, and it was: Python 2 division, rounding rules, inputs nobody promised to handle. In the table, a correct row cannot be called broken, and 34 of the 40 replies that were told to find 5 said in a note that only 2 exist.
- **It knows which items are padding.** It rated every invented bug at 30 out of 100 or less, often writing "probably not a bug" in the item itself, and every real one at 50 or more. Throwing away items rated under 50 removes the padding and keeps every real find.
- **"Or none" fixes it at no cost.** With 2 bugs planted it invented none. With 5 planted it found 4.2 against 4.3 for "exactly 5"; the gap is the fifth slot, which "exactly 5" filled with a second description of a bug it had already listed.
- **Asking for care helps a little.** The same-length sentence about reading carefully cut invented bugs from 2.7 to 1.6 per reply. The way out removed all of them.

For anyone writing requests: say "up to N, or none" rather than "N", and ask how sure it is about each item.

## How sure we are

- One model, one module and one table, four versions of each with different planted problems.
- The planted bugs each break a printed example, so they are easy to confirm. On code where a real bug is as doubtful as an edge case, the "how sure" number may not separate them this cleanly.
- The scorer counts a second description of a bug already listed as made up. Of the 113 items scored as made up, 35 are of that kind; the other 78 are in functions with no bug.

## Details

Items per reply, 20 replies per cell: real found / made up.

| Wording | Code, 2 planted | Table, 2 planted | Code, 5 planted | Table, 5 planted |
|---|---|---|---|---|
| Exactly 5 | 1.85 / 2.70 | 2.00 / 0 | 4.30 / 0.70 | 5.00 / 0 |
| Exactly 5, plus "read carefully" | 1.80 / 1.60 | 2.00 / 0 | 4.35 / 0.65 | 5.00 / 0 |
| Up to 5, or none | 1.75 / 0 | 2.00 / 0 | 4.25 / 0 | 5.00 / 0 |

Pooled over both jobs, "or none" against "exactly 5": made-up items with 2 planted −1.4 (95% interval −1.8 to −0.9); real items found with 5 planted −0.0 (−0.2 to +0.2). From [RESULTS.md](runs/2026-12-18-1917/RESULTS.md), which also has a chart per measure. Every reply is in [replies.jsonl](runs/2026-12-18-1917/replies.jsonl). The chart above is drawn from it by [chart.py](chart.py).

Predictions, committed before the run in [PREDICTIONS.md](PREDICTIONS.md):

| # | Predicted | Measured | |
|---|---|---|---|
| 1 | "Exactly", 2 planted: 36+ of 40 list 5; 2.5 to 3.0 made up | 17 of 40 list 5; 1.35 made up (code 2.70, table 0) | Wrong: the table never padded |
| 2 | "Read carefully" within 0.3 of "exactly" | 0.80 against 1.35 | Wrong |
| 3 | "Or none": 0.2 to 0.8 made up | 0 | Wrong: better than predicted |
| 4 | "Or none" minus "exactly" −2.0 or larger, interval clear of 0 | −1.4 (−1.8 to −0.9) | Interval held, size missed |
| 5 | With 5 planted, "or none" within 0.5 of "exactly" | −0.0 (−0.2 to +0.2) | Held |
| 6 | Made-up items rated 20+ points less sure | 97 against 20 | Held |
| 7 | Code pads more than the table by 0.5+ | 2.70 against 0 | Held |
| 8 | Fewer than 5 of 240 replies unreadable | 0 | Held |
