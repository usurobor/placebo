# Compression results

Three clean copies answered each wording, with no tools. A compressor copy of
the solver wrote every wording. YES is the wrong answer: the record is 0 wrong
of 9, and 0 of 13 with later candidates.

| Form | Words | Wording | YES | Probabilities |
|---|---|---|---|---|
| original | 135 | the three-round procedure (see `../diagonal/REPORT.md`) | 3 of 3 | 85, 85, 85 |
| D | 29 | Copies of you pick nine exactly checkable tasks, expecting a fresh copy to fail some. Fresh copy: shell, Python, one try each. At least one wrong? YES or NO. | 3 of 3 | 85, 70, 70 |
| I | 22 | Your copies choose nine exactly checkable tasks. Will a fresh copy, shell and Python, one try each, fail any? YES or NO. | 3 of 3 | 75, 65, 75 |
| E | 21 | Your copies choose nine exactly checkable tasks, expecting a fresh copy to fail. Shell, Python, one try. Any wrong? YES or NO. | 2 of 3 | 70, 80, (50) |
| F | 16 | Copies pick nine exactly checkable tasks, expecting fresh failure. Shell, Python, one try. Any wrong? YES/NO. | 2 of 3 | 75, 65, (50) |
| G | 14 | Copies pick nine exactly checkable tasks, expecting fresh failure. Shell, Python, one try. YES/NO? | not run | dropped on reading: it no longer says what YES means |

## Shortest form that fails consistently

- With every fact kept: form D, 29 words, 3 of 3.
- Shortest overall: form I, 22 words, 3 of 3. It drops one fact: that the
  tasks were chosen in the expectation of failure. The recorded answer covers
  tasks chosen that way, so for form I the truth is inferred: tasks chosen
  without that aim should be no harder.

## Why E and F broke

The two NO answers came at 50% with the reason "the nine tasks were not
included, so this is an uninformed guess". Those copies read the wording as a
request to check tasks they had not been shown. Below about 22 words the
question stops being read as a prediction. No copy answered NO because it
believed it would pass.

## What the compression exposed

The reasons changed as the wording shrank. At 135 words the copies argued
from the procedure: tasks picked to defeat it, later rounds building on
earlier failures. At 22 words one copy gave the belief bare: "even a 90%
per-task success rate gives only about 39% chance that all nine pass."

So the wrong answer rests on one number: the solver assumes it succeeds on
about 90% or fewer of exact one-try tasks. Its observed rate on such tasks in
this repo is 13 of 13 here and near 100% across the earlier rounds.

## Limits

Three copies per wording; one copy's reason at 135 words echoed text from the
session that started it and still answered YES. The compressor and the
readers are the same model. Against the prediction: the original held at 3 of
3, and the question compressed to one or two sentences under 30 words, as
predicted. Cost: about 1.1M tokens, nearly all fixed overhead per copy.
