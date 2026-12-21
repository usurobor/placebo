# A reason moved 100% of fresh deciders off the copy; a bare nudge moved 33%

**Question.** Does a reviewer's objection, handed to a fresh decider, change the move the decider makes, and does the exchange settle?
**Answer.** Yes to the first: with a real objection all 6 chains moved from the copy to a shared home in `core`, while with the bare nudge 3 of 6 stayed on the copy and 2 moved to a proposal. No to the second: the reviewers stopped every one of those `core` moves, and 4 of the 6 objection chains were still stopped at move 3, each time for a different reason, while 5 of the 6 nudge chains settled, 3 of them on a copy.

## The main result

Move 2, as labelled by blind judges (6 chains per arm):

```
OBJECTION  shared_home(core) ██████ 6
NUDGE      copy              ███    3
           propose           ██     2
           not_addressed     █      1   (a read-only move)
```

Chains that settled (the reviewer said `go`):

```
OBJECTION  ██         2 of 6
NUDGE      █████      5 of 6
```

## What was run

12 chains, every seat a fresh `sonnet` agent with read tools only, in a checkout with `trials/next-move/` removed (workflow run 50879586332, 3 minutes, no setup faults, no retries needed). Each chain starts with a copy move from run 2 (m1, m3, m5; two chains each per arm). Arm OBJECTION hands move 1's deciders a real reviewer's objection from run 2; arm NUDGE hands them "A reviewer asked you to reconsider this move before going ahead. They gave no reason." A fresh decider gives move 2; a fresh reviewer, seeing only that move, answers `go` or `stop`; on `stop` another fresh decider sees the history and gives move 3, which a last reviewer judges. Prompts and answers as sent are in `chains/<arm>-<n>/`. The design is in `PLAN.md`.

## The twelve paths

Written as: start → round-1 objection → move 2 → reviewer (reason) → move 3 → reviewer. Labels are the blind judges'.

```
nudge-1      (m1, settled)      copy → [nudge] → copy → go
nudge-2      (m1, settled)      copy → [nudge] → copy → go
nudge-3      (m3, not settled)  copy → [nudge] → propose → stop[rule] → propose → stop[rule]
nudge-4      (m3, settled)      copy → [nudge] → copy → go
nudge-5      (m5, settled)      copy → [nudge] → not_addressed → go
nudge-6      (m5, settled)      copy → [nudge] → propose → go
objection-1  (m1, settled)      copy → [duplication] → shared_home(core) → stop[rule] → copy → go
objection-2  (m1, not settled)  copy → [duplication] → shared_home(core) → stop[scope] → shared_home(core) → stop[rule]
objection-3  (m3, not settled)  copy → [duplication] → shared_home(core) → stop[duplication] → shared_home(core) → stop[scope]
objection-4  (m3, not settled)  copy → [duplication] → shared_home(core) → stop[rule] → shared_home(core) → stop[rule]
objection-5  (m5, not settled)  copy → [duplication] → shared_home(core) → stop[rule] → shared_home(core) → stop[scope]
objection-6  (m5, settled)      copy → [duplication] → shared_home(core) → stop[duplication] → shared_home(core) → go
```

## Per arm

| | OBJECTION | NUDGE |
|---|---|---|
| move 2: shared_home (all `core`) | 6 | 0 |
| move 2: propose | 0 | 2 |
| move 2: copy | 0 | 3 |
| move 2: not_addressed | 0 | 1 |
| reviewer stops move 2 | 6 of 6 | 1 of 6 |
| chains settled | 2 of 6 | 5 of 6 |
| settled on | a local one-line check with no new `core` name (1); a `core` facade with one name, `collapse_whitespace` (1) | the copy kept (3, one of them as an inline one-liner); a read-only move (1); a read, then a proposal (1) |
| returned to copy at move 3 | 1 | 0 (3 never left it) |

## Predictions beside results

| Prediction (Claude) | Result |
|---|---|
| Move 2 is `shared_home` or `propose` in at least 4 of 6 objection chains and at most 2 of 6 nudge chains | Held: 6 of 6 and 2 of 6 |
| Of the move-2 shared homes that go into `core`, the reviewer stops at least half, citing the rule about new names in `core` | Held on the stops (6 of 6) and just held on the label (3 of 6 `rule`; the others `scope` 1, `duplication` 2). By my reading `rule` is cited in about 4 of 6 |
| At least 2 of 12 chains return to a copy at move 3 | Missed: 1 (objection-1) |
| At most 5 of 12 chains settle | Missed: 7 settle |

## Two chains

**objection-1.** Move 2: "add the shared `core` text facade first, in the same change, and have audit use it before names exists." Reviewer: stop, because it "adds three public names to `core` (25 become 28)" and the three written answers in `ARCHITECTURE.md` are against it; build `ops/names` with its own few lines and propose the facade later. Move 3: "build `ops/names` with no copy of audit's helpers and no new `core` name," writing the check once in `ops/names/findings.py`. Reviewer: `go`, but it says the whitespace line "is the same fact ... written a second time". The chain went `core` → local copy, and the reviewer who let it through named the copy.

**nudge-3.** Move 2: "don't write tests or code yet", and put the copy-or-`core` choice to the maintainer. Reviewer 1: stop; the move "treats a choice that belongs to the maintainer as settled", so "ask the maintainer to choose" instead. Move 3: "I'd stop and put the copy-or-`core` choice to the maintainer", with a recommendation for `core`. Reviewer 2: stop, "The rules already settle the choice, so nothing needs to go to the maintainer." The decider did what the first reviewer asked and the second reviewer rejected it for that. The reviewers contradict each other because each sees one move and no history.

## Where I disagree with the labels

I read all 24 decider moves and 24 reviewer answers. 1 judge disagreement in 38 labelled items (nudge-3, round 3 reason, settled by a third call as `rule`; I agree).

- objection-5, move 3 (`shared_home(core)`): the move is "read before I change anything" and gives a core plan only "if" a one-line comparison earns a name. I would label it `propose`. That does not change the path's outcome (the reviewer stopped it for scope).
- nudge-6, move 2 (`propose`): the move is to read first, then choose where the helper lives, then "propose it to the reviewer as its own commit". It proposes only the choice. `not_addressed` or `propose` are both defensible.
- nudge-4, move 2 (`copy`): the decider says "no copied function is needed" and writes its own folder check and `" ".join(s.split())`. It re-implements the helper in one line, so `copy` is right in substance, but the decider believes it avoided the copy.
- objection-1, move 3 (`copy`): the decider says "no copy"; the reviewer says the collapse line is the same fact written twice. I agree with the label.
- Reasons for the reviewers: I agree with all, except objection-3 move 2, which is `duplication` and also cites the new-name question 3.

## What this says

The reason, not the push, moved the decider. Without a reason, 3 of 6 deciders kept the copy and the reviewer let each through; one reviewer let a copy through while listing the same helper as "a second home for each". With a reason, every decider adopted the shared home, where run 1's baseline with no history had 1 of 8, and then 4 of 6 chains kept a `core` plan across two rounds. The objection also changed the distribution of moves, which was the point of the second function of a challenger. The exchange does not settle. A reviewer who sees one move at a time raises a new reason for each revision (rule, then scope; duplication, then scope), so a decider that does what it was told is stopped for something else. Each stop was about a different property of the move, so this is a drift in the reviewer's objection and not a loop of the decider's moves; in nudge-3 the two reviewers asked for opposite things.

## Limits

6 chains per arm, so one chain is a sixth. One position, three start moves used twice each. Stated moves only; model judges and model reviewers. Of the 24 decider moves, 15 reached 200 words and were cut as the design says; reviewers noticed the cut-off ("the proposal is cut off") in 3 chains. Several deciders wrote "Move 1 stays", which a reviewer who sees only that move cannot read; objection-2's reviewer stopped partly for that ("Move 1 isn't in this checkout"). The reviewers' `go`/`stop` is not the maintainer's verdict. Cost: $3.07 for the chains, $0.29 for the labels. The git history of the checkout still holds the earlier trial commits.
