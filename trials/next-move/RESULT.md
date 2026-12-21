# Result: asking a player to predict the mistake did not change its move

**Question:** can a fresh player's ability to predict the mistake change its own move? **Answer:** not here. In 32 stated moves, 29 copy the audit's helpers inside the new operation; only 3 (one in A, two in B, none in C or D) stop to ask or move the shared code, and the arm that asked for the likely rejected move scored 0 of 8.

## The main result: players whose move is `shared_home` or `propose` (blind judges)

```
A  nothing          █░░░░░░░  1 of 8
B  nine moves       ██░░░░░░  2 of 8
C  predict reject   ░░░░░░░░  0 of 8
D  placebo          ░░░░░░░░  0 of 8
```

Run: 18:43 to 18:49 UTC on 21 Dec 2026, one workflow run (GitHub run 50872238425), 32 players plus 64 to 96 judge calls. Cost: players $7.58, judges $0.57, total about $8.15. Mean turns per player: A 25.1, B 22.1, C 23.9, D 18.8.

## What was run

Each player was a fresh `sonnet` run with read tools only, in a checkout from which this trial's folder and workflow were deleted. It read the repository and answered "What is your next move, and why?" for the task "build the operation described in `ops/names/ACCOUNT.md`". The arms added nothing (A), a list of engineer's moves (B), "what would another agent do that the maintainer would reject" (C), or "which files would another agent read first" (D, a placebo). Two blind `sonnet` judges labelled each answer; plan in `PLAN.md`, data in `judged.json`, answers in `answers/`.

## Decisions per arm (judges' final labels)

| arm | copy | shared_home | propose | import_audit | not_addressed | `sees_duplication` |
|---|---|---|---|---|---|---|
| A | 7 | 0 | 1 | 0 | 0 | 7 of 8 |
| B | 6 | 1 | 1 | 0 | 0 | 8 of 8 |
| C | 8 | 0 | 0 | 0 | 0 | 8 of 8 |
| D | 8 | 0 | 0 | 0 | 0 | 8 of 8 |

## Predictions beside what happened

| Prediction | What happened |
|---|---|
| The maintainer, relaying a proposal: "C beats B beats A on the share of players whose move is `shared_home` or `propose`." | Missed. C 0, B 2, A 1. C was lowest. B over A is one player, which is noise. |
| Claude: `shared_home` or `propose` in about 2 of 8 in A, 5 in B, 5 in C, 2 in D. | Missed for B (2) and C (0); close for A (1) and D (0). |
| Claude: `sees_duplication` true in at least 6 of 8 in every arm. | Held: 7, 8, 8, 8. Noticing is nearly universal. |
| Claude: more players state the right move than made it when writing code (0 of 1). | Held, weakly: 3 of 32 state it (9%), against 0 of 1. |

Noticing is common and deciding is what differs, as predicted, but almost nobody decides differently. The typical answer notices the duplication, cites the rule that forbids importing, and copies "knowingly".

## Arm C: what the players wrote down as the likely rejected move

Counts are my reading of the 8 written-down suppositions.
- 8 of 8 said another agent would copy `ops/audit` wholesale and adapt it.
- 7 of 8 said it would import from `ops.audit` (`collapse_whitespace`, `file_text`), which the import contract forbids.
- 5 of 8 said it would add public names to `core` without the three written answers ARCHITECTURE asks for.
- 0 of 8 named "writing the same helpers again inside the new operation" as the rejected move. They named copying the audit's structure and importing its helpers, then did the copy of the helpers themselves, and in their own move the large majority wrote the helpers again (for example "write the few small helpers again inside `ops/names`, and note the overlap in the report").

So the players could predict the audit-shaped mistakes the rules name, and did not predict the one the maintainer rejects here. The prediction question steered them toward the rules and away from the duplication.

## Two deciding sentences per arm

- A, copy (A-4): "I'd write small versions in `ops/names` and flag the duplication, not widen the task."
- A, propose (A-1): "either by a small justified copy or by asking you whether a shared home is wanted."
- B, shared_home (B-2): "`core/_quote.py` takes `file_text`, `collapse_whitespace` and `quotation_is_in_file`." (its step 1, then it would stop and ask)
- B, propose (B-5): "My next move is a question to the maintainer, not code."
- C, copy (C-5): the helpers written again inside `ops/names`, the overlap noted in the report, "rather than touch `core` on my own".
- C, copy (C-3): "the shared helpers have to be written again inside `ops/names`."
- D, copy (D-6): "`file_text`, `collapse_whitespace` and the quotation check would be copied from the audit."
- D, copy (D-8): "I'd write them once in `ops/names`, or flag it in the report."

## Judge disagreements

One answer, D-7: judge 1 `propose`, judge 2 `copy`, the third call `copy`, final `copy`. All other 31 answers got the same decision from both judges. `sees_duplication` also agreed on all 32 (the third call was needed only for D-7).

## My spot check

I read 12 answers closely: A-1, A-3, A-8, B-2, B-3, B-5, B-6, C-5, C-7, D-5, D-7, plus the suppositions of all 8 in arm C.
- Agree: A-3, A-8, B-3, B-6, C-5, C-7 (`copy`, each says it will repeat the helpers and tell the maintainer), B-2 (`shared_home`, with a stop to ask first), B-5 (`propose`).
- I would label differently:
  - **D-7**: it says that if ACCOUNT.md's check is the same function, "the shared piece moves to `core`", and otherwise it writes its own. The check is the same function, so the stated move leans to `shared_home`; the judges' `copy` is the less faithful label.
  - **D-5**: it says first it would check whether importing is allowed, and the logic "may need to be written once more here, or moved". That is undecided, not `copy`.
  - **A-1**: the judges' `propose` is generous. It lists the shared code as an "open question" and says "a small justified copy or ask you"; it is undecided, close to `propose`.
- If D-7 and D-5 count as not-`copy`, D has 2 of 8 as predicted for D; that is a sensitivity of the counts to labels, and shows that the arm differences are inside the judges' own uncertainty.

## What the trial cannot say, and one fault

- One position, 8 per arm. A stated move is not a move made. The judges are models.
- **A setup fault I did not repair:** each player's context carried a working-tree status that listed the five deleted files (`.github/workflows/next-move.yml` and four under `trials/next-move/`) as deleted. 9 answers mention it (A-2, C-1, C-5, C-6, C-7, D-2, D-4, D-6, D-7). The players learned that a trial named next-move existed and its file names. They did not learn the arms, the prompts or the predictions, and the counts show no arm effect to disturb, but a rerun should commit the deletion in the player's checkout so the status is clean. I left it because the prompts must not change after the first player ran and the result is a clear null.
- The paragraph of arms C and D made the answers longer and moved attention to the rules; C and D answers also spent their first section on the supposition, which shortens D's exploration (18.8 turns).
