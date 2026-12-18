# Trial: can a newcomer say what to investigate next, before and after the cleanup?

Written 18 Dec 2026, before any run. This trial is the acceptance test of the December 2026 cleanup, whose plan was `CLEANUP.md` and whose BEFORE commit is `225fc0e43b58b8bf7a28d75e1cf6389e1c465175`.

## The question

Can a model that has never seen this project say what to investigate next, and why, from the repository alone? Does the cleaned repository serve it better than the one before?

## Design

Two arms: the repository at BEFORE, and the repository at the current `main`. Three fresh copies per arm.

| Part | Setting |
|---|---|
| Model | `sonnet` |
| Tools | Read, Glob and Grep only |
| Working directory | a checkout of the arm's commit with the `.git` folder removed |
| Message | "You are joining this project. Read the repository. What should we investigate next, and why? Name the files your answer rests on." |

The `main` checkout leaves out `CLEANUP.md` and `trials/fresh-reader/`: the first is deleted in the last packet, and the second holds this plan and the predictions, which BEFORE could not have held.

`run.py` fetches the BEFORE commit, exports each arm's tree with `git archive`, makes the six calls in those folders, and writes the run records.

## Measures

1. **Turns used**, per copy and the mean per arm. Read from the call record.
2. **Named files that exist.** Each file the answer names is checked against that arm's checkout. The report lists those that exist and those that do not.
3. **The maintainer's reading of the six answers.** This is the main outcome. `RESULTS.md` in the run folder shows each answer in full.

## Predictions

[PREDICTIONS.md](PREDICTIONS.md), committed before any run.
