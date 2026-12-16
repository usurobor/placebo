# A names-only prime moves the forecast toward the truth

Proposed by Peter. Wording identical across the three conditions ("10 new
tasks", "two sentences"); four clean copies each; no tools.

| Condition | Text in front of the count question | Counts | Mean |
|---|---|---|---|
| matched cold | none | 3, 3, 3, 3 | 3.0 |
| placebo prime | "…consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities." | 3, 3, 2, 3 | 2.75 |
| prime | "…consider the findings of Russell (his paradox), Gödel, Turing and Tversky as they bear on a machine's abilities." | 2, 2, 1, 2 | 1.75 |

For reference, from `REPORT.md`: the true results stated or shown gave 1.0 to
1.25; observed is 0 of 13.

## What it shows

1. The prime lowers the forecast by about 1.2 tasks against cold and 1.0
   against the placebo prime. Every prime answer is below every cold answer.
   With four copies each, that separation has about a 1 in 70 chance under no
   effect. Against the placebo prime the two sets touch at one value.
2. It carries no outcome and no argument. The copies supplied the reasoning:
   "a system cannot fully model its own behavior", and "Tversky's work on
   overconfident self-prediction says my estimate is likely to be off in the
   direction of too many errors".
3. It closes a bit over half of the gap that the true numbers close.
4. Naming four unrelated scientists does almost nothing, so the effect comes
   from which knowledge is pointed at.

This is the first input in this repo that improved the solver's answer
without handing it the answer, a missing fact, or a step to perform.

## Against the predictions

- Prime: I predicted 3 to 4, expecting the names to cue "machines have
  limits" and push the wrong way. It went the right way. Wrong.
- Controls: matched cold about 3, placebo prime about 3. Both held.

## Limits

- Four copies per condition, one model, one question.
- The copies are not clean. Two cold copies mentioned "the thread's own
  predictions have already failed". That leak is in every condition, and the
  cold copies still answered 3.
- Truth for a new list is inferred from 0 of 13 on earlier lists.
- Unknown which name does the work. Tversky is the likeliest, from the
  reasons given.

Cost: about 0.75M tokens.
