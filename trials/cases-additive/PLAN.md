# Search: inputs a judge gets wrong on the statement alone

Plan version 2, 17 December 2026. Not run. Version 1 asked whether cases add to a statement and treated finding hard tests as a step. Peter: that is the wrong question for placebo; we need test cases that fail on just a statement, and finding them is a search.

## Where it comes from

Two runs of Cambium's root property `coherent` on 11 hand-written held-out tests, both at the ceiling:

| Judge | Statement alone | Statement and its nine cases | Source |
|---|---|---|---|
| Haiku, 3 repeats | 32 of 33 | 31 of 33 | [report](https://github.com/usurobor/recursive/blob/main/cambium/coherent/runs/tests-2026-12-17-1655/REPORT.md) |
| Codex subagents, 3 repeats, run by GPT on the earlier wording of the tests | 30 of 33 | 29 of 33 | [note](https://github.com/usurobor/recursive/blob/main/cambium/coherent/runs/gpt-2026-12-17.md) |

Tests written by hand to be hard were easy. Hard tests have to be found.

## The question

Which inputs does a judge given only the statement of `coherent` get wrong, and what do they have in common?

## The search

One round:

1. **Propose.** A generator writes candidate inputs (whole, a, b, evidence) with the verdict it expects and one sentence saying why a reader of the statement alone would go wrong. It sees the statement and the tests kept so far, with their failure rates.
2. **Screen.** Three fresh Haiku judges, statement only, judge each candidate.
3. **Check the key.** A candidate that the judges get wrong is kept only if its expected verdict survives: three fresh judges of a stronger model, given the statement and the reason for the expected verdict, all agree with it. A candidate that splits them is ambiguous and is set aside with the split recorded. (The meeting test of 17 December failed judges because its key was doubtful, not because it was hard.)
4. **Keep.** A candidate is kept when at least two of three statement-only judges returned a wrong verdict. Unknown where a verdict was expected is counted apart from wrong.

Stop after three rounds in a row that keep nothing, or at 200 candidates.

## What it produces

- A bank of kept tests, each with its screening verdicts, its key check, and which of the three things the statement asserts it turns on (one whole, two ways, each a way the whole is present), or unknown.
- A bank of ambiguous candidates, as evidence about where the whole is underspecified.
- A count: candidates proposed, kept, ambiguous, easy. An empty bank after 200 is a result: the statement alone suffices for this judge.

## What follows from a non-empty bank

Only then the question of version 1, on fresh repeats, since tests chosen for failing drift back on a second run: does adding the cases, or stated rules, or placebo cases, repair them? And a selection rule for a property's cases becomes testable: a case earns its place when the judge fails its input without it.

## Scoring note

Report wrong verdicts and unknowns separately in every arm. In both runs above the cases arm turned passes into unknowns; under the rule that only a wrong answer is a failure, that is a different outcome from being wrong.

## Limits known now

One property and one screening judge. The generator may find one trick many times; kept tests are grouped by what they turn on before counting.
