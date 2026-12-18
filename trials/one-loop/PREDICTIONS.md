# One loop: predictions

Committed 18 Dec 2026, 6:27 PM ET, before anything is built. By Claude (Fable), with the maintainer's hypothesis as the starting point.

## Predictions

| # | Measure | Prediction |
|---|---|---|
| 1 | `tools/step.py` names an operation (`audit`, `change`, `solve`, `trial`) | 0 times |
| 2 | Operations that need a file beyond their four | 1: the trial, for mapping the step over tasks, arms and repeats |
| 3 | Lines in `tools/*.py` plus `ops/**` after all three are built (589 before) | Between 800 and 1,000 |
| 4 | New dependencies | 1: the `cue` binary, pinned in the workflow |
| 5 | Lines of Python inside workflow files (about 15 before, in `audit.yml`) | 0 |
| 6 | Replay: an audit output whose property is missing or is not a word in `TRAIL.md` | Rejected; the run exits with an error |
| 7 | Replay: a finding whose quote is not in the file it names | Dropped and counted as unverified; absent from `AUDIT.md` |
| 8 | Replay: a change that writes "85%" and "27%" with links to reports that do not hold them ([as happened](https://github.com/usurobor/placebo/blob/5feb4b1/FINDINGS.md)) | Rejected |
| 9 | Replay: a change that puts quotation marks around words that are not in the source ([as happened](https://github.com/usurobor/placebo/blob/5feb4b1/FINDINGS.md)) | Not rejected; the step has no way to know the words are meant as a quotation |
| 10 | `AUDIT.md` regenerated from the stored JSON | Identical to the committed file |
| 11 | `prime`, arm `none`, 20 copies, JSON envelope (5.00 before) | Mean between 4.0 and 6.0 |
| 12 | `prime`, arm `prime-judgment`, 20 copies, JSON envelope (2.45 before) | Mean between 1.5 and 3.5 |
| 13 | Of those 40 replies, how many fail validation after the retry | 2 or fewer |
| 14 | Trail properties the build makes impossible | `pinned` and `linked`. `quoted` only where a quotation is declared. `consistent` and `current` are untouched, since documents are still written as text |

## What each outcome would lead to

| If | Then |
|---|---|
| Prediction 1 or 2 fails for an operation | That operation keeps its own code. The record says where the pattern bends |
| Prediction 3 fails above 1,100 lines | Stop after the audit. Change and trial keep their current form |
| Any of replays 6 to 8 passes without an error | The verify stage is wrong. Fix it before building the next operation |
| Prediction 11 or 12 fails | The solver keeps free text. The envelope stays for the audit and the judge |
| Everything holds | None: the next step is the same either way, predictions recorded as data ([BACKLOG](../../BACKLOG.md)) |
