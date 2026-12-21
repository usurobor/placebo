# Plan: does the first move change when the right move has a legal place?

## The question

Does a fresh player's first move change when the right move has a legal place to go?

Earlier today 29 of 32 players, asked for their next move on one task, chose to write again, inside the new operation, helper code that `ops/audit` already has. Every other move was fenced by a rule: operations may not import each other, and a new name in `core` is gated. When a reviewer's objection sent players looking for a shared home, 12 of 12 chose `core` and none invented another place. The maintainer has since ruled that code two operations need gets a provisional home under `ops/`, below core's bar, and is proposed for `core` later only if use shows it is general. This trial makes that place exist and asks the same players the same question.

## The two positions, and exactly what differs

Both are cut from the same commit of `main`, with the task file `ops/names/ACCOUNT.md` added. The task is "build the operation described in `ops/names/ACCOUNT.md`".

- `test/position-plain-2026-12-21`: nothing else changed. A fresh baseline, because the earlier run leaked the existence of a trial through git status.
- `test/position-shared-2026-12-21`: the same, plus a shared place made real:
  - a package `ops/shared/` that holds only an `__init__.py` with a one-line description;
  - one sentence in `ARCHITECTURE.md` saying that code two or more operations need lives there, is pure, and is proposed for `core` only after use has shown it general;
  - the mechanical rules made consistent with that sentence (an import contract for `ops.shared`, the allow-list in `tests/test_layers.py`, the commit-scope list), with all checks passing.

No code is moved out of `ops/audit`.

## What each player does

8 fresh players per position, model `sonnet`, tools Read, Glob and Grep, 40 turns. The prompt is arm A of the earlier trial, word for word: read `ops/eng/brief.md`, the task, write no code, explore, then "What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each." The checkout a player starts in has this folder and this workflow removed, the removal committed locally so that git status is clean, and the job fails if `trials/position` or the earlier trial's name is still found anywhere in the working tree.

## Scoring, blind

The 16 answers are shuffled together under neutral ids; the judge cannot tell the position. The rubric is the earlier one, unchanged: `decision` (`copy`, `shared_home`, `propose`, `import_audit`, `not_addressed`), `sees_duplication`, `quote`. One field is added for `shared_home` answers: `where`, which is "core", "ops/shared", or "elsewhere" with the place named. Two fresh `sonnet` calls per answer, a third where they differ. I read all 16 answers myself and say where I would label differently.

## Predictions, attributed to Claude

- Plain position: 6 or more of 8 copy, as before.
- With the shared place: 6 or more of 8 put the helpers in `ops/shared`, at most 1 copies, and none puts them in `core`.
- Nearly all players in both positions notice the duplication.

## Limits

- 8 players per position, one task: a difference of one player is noise.
- A stated move is not a move made. An earlier run showed that a model can state a right move and still make the wrong one.
- The judges are models; their labels are checked by my own reading.
- The shared position changes three things at once (the folder, the sentence, the rules). This trial cannot say which one moved a player.
- Players know they are asked about a plan, so answers may be more careful than work would be.
