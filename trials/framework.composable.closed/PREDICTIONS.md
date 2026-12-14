# Predictions: first run of the runner on `framework.composable.closed`

Written 14 December 2026, before any reader ran.

**What this run tests.** The machinery end to end: compile a leaf and its casebook into one file, run readers, score by script. Six cases and one run per arm cannot show whether the leaf's text helps.

**Arms.** `none`: the property's one-sentence statement. `leaf`: the statement, the reason and the check text. Both arms get the same answer format. Reader: Claude Haiku, one run per case per arm, with the subject's name and the page's address.

**Score.** Correct = verdict equals the key and the quote is found on the page, both by script.

| # | Prediction |
|---|---|
| 1 | The scorer proof holds: key 6/6, empty 0/6, flipped verdicts 0/6. |
| 2 | `none` gets 5 or 6 verdicts right; these subjects are famous. |
| 3 | Fewer quotes are found on the page than verdicts are right, in both arms; exact copying is where readers slip. |
| 4 | The arms differ by at most one case on the correct count. |
| 5 | `JUnit 4 runners` is the case most likely to be answered `pass` or `unknown`, in either arm. |
