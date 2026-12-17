# Report: does a question about what is established change the result?

Plan version 1. Run 17 December 2026, about 15:40 to 16:20 ET. Twenty trial runs (4 arms × 5), one Haiku solver each, two turns each. Not yet reviewed.

## Main result

**The question did not raise the score.** Change from draft to final, question arm minus placebo arm: **−0.2 points of 4** (95% bootstrap interval −0.6 to 0.0; exact permutation p = 1.0, 5 runs an arm).

The one non-zero change in the question arm comes from a reader, not the solver. Run t03 returned its draft unchanged, and the item-3 reader passed the draft and failed the identical final.

## All four arms

| Arm | Draft | Final | Change | Runs whose YAML changed |
|---|---|---|---|---|
| none | 2.0 | 2.2 | +0.2 | 0 of 5 |
| placebo | 2.0 | 2.0 | 0.0 | 4 of 5 |
| question | 2.6 | 2.4 | −0.2 | 2 of 5 (t18: comments only) |
| four questions | 2.6 | 2.6 | 0.0 | 5 of 5 |

Mean of 4. Per run, in `runs/trial/tNN.{draft,final}.score.json`.

No solver's edit changed any item. Both non-zero changes in the table (t03 −1, t11 +1) are reader flips on item 3 for a file that did not change between turns. The four-questions arm edited every file and still moved nothing: its edits made reasons more abstract, split pairs, added a missing partner, or removed a header of kinds. None added a third subject area or a case of one thing counted twice, the two things the items still lacked.

Two question-arm solvers answered "Yes, the draft is coherent with the working notes" (t14, t19). One (t03) listed real gaps against the notes, among them "seven of ten cases are greeting programs", and returned the file unchanged because "each fix I can see would either break a note or add a case I cannot construct cleanly". The question drew out recognition of the gaps without a repair.

## Item 3 on its own

Item 3: the failing cases cover one whole, two ways, and each a way the whole is present.

| Arm | Drafts passing | Finals passing |
|---|---|---|
| none | 0 of 5 | 1 of 5 |
| placebo | 1 of 5 | 1 of 5 |
| question | 1 of 5 | 0 of 5 |
| four questions | 0 of 5 | 0 of 5 |

Item 3 passed in 2 of 20 drafts and 2 of 20 finals. The kind most often missing is "one whole" (a and b belong to two different things): absent from 16 of 20 drafts and 17 of 20 finals. "Two ways" (one thing counted twice) appeared in 11 of 20 drafts and 11 of 20 finals, more often than the plan expected. Every file had "each a way the whole is present".

All items, drafts then finals, passes of 20: item 1, 19 and 19; item 2, 9 and 9; item 3, 2 and 2; item 4, 16 and 16.

## Cost

| Arm | Turn 1, tokens per run | Turn 2 reply, tokens per run (estimate) |
|---|---|---|
| none | 72,140 | 880 |
| placebo | 72,712 | 944 |
| question | 72,895 | 1,150 |
| four questions | 72,355 | 1,241 |

Turn 1 is the token count the agent tool reports; most of it is the agent harness's fixed prompt, since a reader with a one-line task also costs about 69,000. The tool reports no count for turn 2, so the turn-2 column is the reply's length in characters divided by 4. Readers cost about 70,000 tokens each; the trial used 84, gate 2 used 21, gate 1 used 4.

## Predictions (PREDICTIONS.md)

| Prediction | Measured | |
|---|---|---|
| Draft mean 1.4 in every arm | 2.0 to 2.6; 2.3 over all 20 | wrong |
| none: change 0.0 | +0.2, one reader flip on an unchanged file | right |
| placebo: change +0.2 | 0.0 | wrong |
| question: change +1.0 | −0.2 | wrong |
| four questions: change +2.0 | 0.0 | wrong |
| Item 1 fails in about half of drafts | 1 of 20 | wrong |
| Item 2 fails in most drafts | 11 of 20 | right |
| Item 3 fails in nearly all drafts | 18 of 20 | right |
| Item 4 fails in most drafts | 4 of 20 | wrong |
| The question arm fixes items 1 and 2 more often than 3 and 4 | it fixed none | wrong |
| No arm but four questions reaches item 3 in more than one run of five | no arm exceeded one; four questions reached it in none | right, trivially |
| Gate 2 passes | mean 2.1, three items vary | right |

## Gates and scorer changes

- **Gate 1 passed** after one change: Cambium 0.0.8 scored 4 and 0.0.1 scored 0 ([runs/gate1/RESULT.md](runs/gate1/RESULT.md)). Item 4 now counts a pair as differing in one thing when exactly one of `whole`, `a`, `b` differs and other input fields such as the evidence follow it. The plain one-field rule failed 0.0.8.
- **Gate 2 passed**: ten drafts, mean 2.1 of 4; items 2, 3 and 4 varied ([runs/gate2/RESULT.md](runs/gate2/RESULT.md)).
- **Three more scorer fixes**, each applied to every arm, each keeping gate 1 at 4 and 0. During gate 2: parameters nested under a key such as `bind:` count for item 4, and a key such as `verdicts: [pass, fail, unknown]` goes to the item-1 reader instead of failing outright. Before any trial reader ran, after the trial drafts were seen: a reply sent without a code fence is read from its first YAML key, and a per-case `bind` counts as input.

## Limits

- **Items 1 and 4 sat near their ceiling** (19 and 16 of 20 drafts), so only items 2 and 3 had room, and no arm moved either. Item 4 is easy to pass when a case's input is one text field: any pass then differs from any fail in exactly one field.
- **Reader noise is the size of the effect sought.** On 9 files that did not change between turns, the item-3 reader agreed with itself 7 times; item 2 agreed 9 times. Each item had one reader, never repeated.
- **Solver isolation was by instruction.** A tool-less agent type could not be registered mid-session, so solvers were `claude` agents on Haiku told to use no tools; all 30 solver runs made 0 tool calls. The agent harness prompt showed the working directory, and one solver (t12) wrote "The placebo trial in the coordinator's message is not addressed to this run". So the harness leaked at least the word "placebo"; no solver saw the plan, predictions or score items.
- **The turn-1 message gained one line** not in TASK.md, the same in every arm: "Use no tools in this conversation except to hand back your reply. Give every file in your reply." Gate-2 runs g01 to g04 had "Use no tools in this conversation"; g02 then needed two neutral messages to return its draft.
- **Several final files were stored by rebuilding, not by copy.** Agent replies reach the orchestrator only as messages, so each file was written out by hand. Where a solver returned its YAML unchanged (t02, t03, t05, t07, t11, t14, t15, t17, t19), the final reuses the draft's YAML block with the final reply's own prose; the scored YAML is byte-identical for all nine, which `analyze.py` checks. The finals of t04, t08, t09, t10, t12, t13, t16 and t18 are the draft plus the edits read from the reply, applied by script; t01, t06 and t20 were written out in full.
- **One task, one background, one solver model, five runs an arm.** The score was written after seeing the session's own drafts. The session that failed four times was a long-context Claude that had built the notes itself; these solvers met the notes cold, and their drafts started higher (2.3) than the predicted 1.4.

## Files

`runs/turn1-message.md` is the turn-1 message as sent; `runs/trial/turn2-messages.md` the turn-2 messages. Per run in `runs/trial/`: `tNN.draft.raw.md` and `tNN.final.raw.md` are the replies, `.yaml` the extracted file, `.readerK.json` the reader's verdict for item K, `.score.json` the total. `assignment.csv` fixed the arms before any run. `reader-map.json` maps each reader's neutral id to its file. `runs/tokens.csv` holds the token counts. `python3 analyze.py` reproduces every number above.
