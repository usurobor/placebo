The machinery this trial used was removed in the December 2026 cleanup; it is readable at https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/properties.

# First run of the runner on `framework.composable.closed`

14 December 2026. Two arms, six cases, one run per case per arm, reader Claude Haiku. Scored by script in the `loops` workflow. Twelve reader calls, about 712,000 tokens.

**The machinery works end to end.** The leaf and its casebook compiled into `trial.json`; readers returned JSON in the asked shape twelve times of twelve; the scorer proved itself (key 6/6, empty 0/6, flipped verdicts 0/6) and scored both arms.

| Case | Key | none | leaf |
|---|---|---|---|
| Hamcrest matchers | pass | correct | correct |
| JavaScript promises | pass | correct | correct |
| LINQ query operators | pass | unknown | correct |
| JavaScript callback style | fail | unknown | pass (wrong) |
| JUnit 4 assertion methods | fail | unknown | fail, quote not on page |
| JUnit 4 runners | fail | unknown | unknown |
| **Correct** | | **2 of 6** | **3 of 6** |

Six cases and one run cannot separate the arms. What the run shows is about the casebook and the runner.

## What it showed

1. **No reader got a fail case right, in either arm.** A page states what an operation returns; it rarely states that no combining operation exists. The fail side needs pages where the authors say so, which is usually the page introducing the replacement.
2. **The callback case points at the wrong page.** The page is the guide to promises. One reader said the page does not cover the subject; the other answered about promises. The case fails `case.agreed` as written.
3. **The runners case is undecidable from its page.** Both readers answered unknown, as its lesson row expected.
4. **A reader with one sentence about the property says unknown four times in six.** With the check text it committed five times in six, and was right four times.
5. **Readers do not see the page.** The fetch tool hands them another model's account of it, with markdown marks added. One reader said so. Quotes still matched eleven times in twelve after the scorer dropped the marks, a change made after seeing the answers.
6. **Cost is overhead.** Each call used about 59,000 tokens to read one page and return one line.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | Scorer proof holds | held |
| 2 | `none` gets 5 or 6 verdicts right | wrong: 2, with four unknowns |
| 3 | Fewer quotes found than verdicts right | wrong: quotes found 6 and 5 of 6, verdicts right 2 and 4 |
| 4 | Arms differ by at most one case | held: 2 and 3 |
| 5 | Runners is the case most likely missed | held for runners; callback and assertions were missed as often |

## Next

- Casebook loop: re-source the three fail cases from pages where the authors state the limit; delete those that have none.
- Runner: the workflow fetches each page and hands readers its text, so the reader and the scorer see the same thing and a call costs a few thousand tokens. This needs the model token in the repository.
