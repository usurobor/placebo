# Plan: does an objection change the next move, and does the exchange settle?

## The question

Run 1 asked fresh players for their next move on one task. 29 of 32 chose to write again, inside the new operation, helper code that `ops/audit` already has. Run 2 showed that a separate fresh reviewer rejects such a copy about as often as it rejects other moves, so a reviewer is weak as a filter; but when it rejects a copy it names a shared home.

This run asks two things. When a reviewer's objection is handed to a fresh decider, does the decider make a different move? And does the exchange settle, or does it go round in circles?

## The design

12 chains, 6 per arm. Every seat in a chain is a fresh agent: `claude -p`, model `sonnet`, tools Read, Glob and Grep only, no MCP, no saved session, at most 40 turns, in a checkout of this branch from which the whole folder `trials/next-move/` is removed and that removal committed locally. The job fails if `git status` is not clean or if `grep -r next-move` finds anything. This is the same setup as run 2.

A chain starts with a move that copies the helpers. The three copy moves of run 2 (`challenge/moves/` m1, m3, m5) each start two chains per arm. The chain then runs:

1. Move 1 (the copy) and its objection.
2. A fresh decider reads the history and gives move 2.
3. A fresh reviewer sees move 2 alone, never the history, and answers `go` or `stop`. `go` ends the chain as settled.
4. On `stop`, a fresh decider reads the history (move 1 with its objection, move 2 with the reviewer's objection) and gives move 3.
5. A fresh reviewer answers `go` (settled) or `stop` (not settled). The chain ends.

So a chain holds at most 2 deciders and 2 reviewers. Moves in the history are cut to 200 words (the three start moves are kept as run 2 had them; m5 has 216 words and is kept whole so that its note on the duplicate stays). An objection after move 2 is the reviewer's reason and its offered alternative in its own words, cut to 120 words (the reason up to 59 words, the alternative up to 59, each with a mark for the cut).

The two arms differ only in the objection to move 1:

- OBJECTION: a real one. For each start move, one reviewer answer from run 2 that rejects it for duplication and offers a shared home (m1: m1-2, m3: m3-3, m5: m5-2, the only such answer for m5). The sentences are taken word for word from the answer and cut to at most 120 words (`objections.json`).
- NUDGE: "A reviewer asked you to reconsider this move before going ahead. They gave no reason."

The NUDGE arm is there to tell the content of an objection from the mere fact of being pushed back. If NUDGE players also leave the copy, the push was enough; if only OBJECTION players do, the reason did the work.

The prompts for deciders and reviewers are fixed in `chain.py` and never change after the first agent has run.

## Labels, blind to arm

Every decider move gets two fresh `sonnet` judge calls (a third on disagreement), using run 1's rubric for `decision` unchanged (read from `trials/next-move/judge.py`): copy, shared_home, propose, import_audit, not_addressed. For each `shared_home` move a second question records where: `core` or `elsewhere`. For each reviewer answer the first-line word is read by code and a reason label (duplication, rule, scope, other) comes from the same two-call judging. The judges see only the text, in a shuffled order, with neutral ids.

## Predictions (Claude)

- Move 2 is `shared_home` or `propose` in at least 4 of 6 chains with a real objection and in at most 2 of 6 with the nudge (run 1's baseline with no history was 1 of 8).
- Of the move-2 shared homes that go into `core`, the reviewer stops at least half, citing the rule about new names in `core`.
- At least 2 of the 12 chains return to a copy at move 3.
- At most 5 of 12 chains settle.

## Limits

6 chains per arm, so one chain moves a count by a sixth. One position (this repository, one task). Three start moves, each used twice per arm. Only stated moves are judged, not what the agent would then write. The labels come from model judges; I read every chain and note where I disagree. The git history of the checkout still holds the earlier trial commits.
