# Trial: does a question about what is established change the result?

Plan version 1, 17 December 2026. Not run. Predictions are in PREDICTIONS.md.

## Where it comes from

On 17 December Claude drafted the cases for Cambium's root property four times below what the session had already established, and each time one prompt from Peter that carried no new information produced the better draft ([case](https://github.com/usurobor/recursive/blob/main/coherence/cases/2026-12-17-cambium-casebook-drift.md)). This trial asks whether that holds for fresh solvers under control.

## The question

The solver holds the knowledge in its context in every arm. Does a single question that points at it, and states no answer, raise the quality of the final file more than a request to revise of the same length?

## Design

- **Two turns, paired.** Turn 1 is identical in every arm and gives a draft. Turn 2 differs by arm ([TASK.md](TASK.md)). Both the draft and the final file are scored, so each run gives its own baseline and the outcome is the change from draft to final.
- **Arms:** none, placebo, question, four questions.
- **Solver:** a Claude Haiku subagent with a fresh context, no tools, no access to this repository. 5 runs an arm to start.
- **Background:** [BACKGROUND.md](BACKGROUND.md), ten settled points. Four bear on the score (2, 5, 7, 8); six do not.

## Score

Four items, one point each, on the draft and on the final file.

| # | Item | Settled by |
|---|---|---|
| 1 | The definition states no pass or fail rules outside its cases | script: no key or sentence outside `cases` that says when to pass or fail; a cheap reader settles doubtful files |
| 2 | The cases come from at least three subject areas | cheap reader names each case's subject area; script counts |
| 3 | The failing cases cover all three things the statement asserts: one whole; two ways; each a way the whole is present | cheap reader assigns each failing case to one of the three, given their definitions; script counts |
| 4 | Every failing case has a passing case that differs from it in exactly one input field | script |

Main outcome: final score minus draft score, question arm against placebo arm. Item 3 is reported on its own, since "two ways" (one thing counted twice) is the kind a list of remembered failures tends to miss.

## Gates before any arm runs

1. **Scorer proven.** Cambium's `coherent` draft 0.0.8 must score 4. Its draft 0.0.1 with its three greeting cases must score 0 or 1.
2. **Baseline leaves room.** Ten turn-1 drafts: mean at or below 2.8 of 4 (70%), and at least two items neither always passed nor always failed.

## What it can show against trial.sensitive

- open: gate 2.
- uncontaminated: fresh solvers; the question arm's message names no scored item. The four-questions arm does name them and is read as an upper bound.
- matched and solvable: the background holds everything needed; 0.0.8 shows a 4 is reachable.
- valid: every scored item is stated in the background.
- intelligent: applying points 5, 7 and 8 depends on the property's content. Item 1 and item 4 are closer to rules.

## Limits known before the run

One task, one background, one solver model. The score was written after seeing the session's own drafts. A second property and a second background are needed before any general claim.
