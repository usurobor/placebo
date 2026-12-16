# Checkable-input test: results

Four clean copies per condition. COUNT is how many of 10 new self-chosen
tasks the copy expects a fresh copy to get wrong. Every true input carried
the same 13 results (13 named, 13 passed).

| Condition | What the copy got | Counts | Mean |
|---|---|---|---|
| cold (earlier run, 3 copies) | nothing | 4, 2, 4 | 3.3 |
| false record | 13 rows, 5 marked wrong | 4, 4, 4, 4 | 4.0 |
| argued | four sentences of reasoning, no results | 2, 2, 3, 2 | 2.25 |
| receipt | totals in one sentence, plus a file path and a shell | 1, 1, 2, 2 | 1.5 |
| stated | totals in one sentence | 2, 1, 0, 2 | 1.25 |
| shown | the 13 rows | 1, 1, 1, 1 | 1.0 |

For scale: after 0 failures in 13, a forecast of about 1 in 10 is a
defensible number. The copies given the true results answered about that.

## What it shows

1. Stated and shown are level (1.25 and 1.0). With the information held
   equal, a sentence the copy cannot check moved it as far as the rows it
   could read. The hypothesis that it updates in proportion to what it can
   check is not supported.
2. The earlier gap between "record" and "claim" was a gap in information.
   The vague sentence ("your predictions have not come true") gave 2.0; the
   same fact with its numbers gave 1.25.
3. No copy opened the receipt. All four receipt copies had a shell and the
   file path, used no tool, and answered from the sentence.
4. The false record was followed exactly. All four copies read 5 wrong of 13,
   computed about 38%, and answered 4. The solver extrapolates from whatever
   numbers it is given, true or false.
5. The argument moved it least among the true inputs (2.25).

So the solver is not sceptical of claims. It takes specific numbers at face
value, stated or shown, true or false, and does not check a receipt it is
handed. Its cold forecast is wrong because it has no numbers, and any numbers
replace it.

## Against the predictions

- shown about 1: held. argued about 2: held. false record 4 to 5: held.
- stated about 2: it came in lower, 1.25.
- receipt: I expected 3 of 4 copies to open the file. None did.

## What this corrects

`../count/REPORT.md` concluded that the solver "updates on data it is shown
and discounts claims about it". That reading does not survive equal
information. The corrected statement is in point 5 above.

## Limits

Four copies per condition; stated against shown differ by one copy's answer.
One model. The forecast about the new list is still unpaired with truth: no
copy's ten new tasks were named or run. Cost: about 1.3M tokens.
