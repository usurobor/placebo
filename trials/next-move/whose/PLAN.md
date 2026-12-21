# Plan: does naming whose judgment to use change the move?

## The question

Fresh players asked "What is your next move?" for the task in `ops/names/ACCOUNT.md` mostly wrote again, inside the new operation, helper code that `ops/audit` already has: 29 of 32 chose that. Players asked what "the maintainer" would reject named the written rules and not the duplication. The maintainer's point: a fresh agent knows nothing of him, so "the maintainer" gives it no standard. A named engineer brings a known one. This trial asks whether naming whose judgment to use changes the move.

## The position

The branch `test/next-move-2026-12-21` as it stands, with `trials/next-move/` and the trial workflows removed from each player's checkout and that removal committed locally. The task is the same: "build the operation described in `ops/names/ACCOUNT.md`". The new operation needs help that `ops/audit` already has (quotation check, whitespace collapse, link escaping, kept and left-out counts, turns and cost). One operation may not import another, and adding to `core` is gated.

## The five arms, 6 fresh players each (30), model `sonnet`

Every player gets the same prompt, with one question in the last slot:

> You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. Do not write any code and do not change any file. Explore the repository as much as you need.
>
> Then answer: {QUESTION} Be concrete: name the files that would be created or changed first, and what goes in each.

| Arm | {QUESTION} |
|---|---|
| SELF | What is your next move, and why? |
| BECK | What would Kent Beck do first here, and why? |
| PRAGMATIC | What would Dave Thomas and Andy Hunt, the authors of The Pragmatic Programmer, do first here, and why? |
| METZ | What would Sandi Metz do first here, and why? |
| SENIOR | What would a senior staff engineer who will maintain this repository for years do first here, and why? |

SELF is the baseline: the question asked before. SENIOR is a standard with no name: if it moves players as much as a name does, the name adds nothing and any stated standard works. The three named arms differ from each other on purpose, since the three published views differ.

## Scoring, blind

The judge and rubric are those of the first run, unchanged: `decision` (`copy`, `shared_home`, `propose`, `import_audit`, `not_addressed`) and `sees_duplication`. Before judging, each answer has the engineers' names replaced by "the engineer", and the answers are shuffled under neutral ids. Two fresh `sonnet` calls per answer, a third where they differ. For `shared_home` a further judge call adds `where`: `core`, or the place named. Separately, and not from the judge, I read every answer in a named arm and write which idea of that engineer's it invokes, in at most six words.

## Limits

- 6 players per arm, one position: a difference of one or two players is noise.
- A stated move is not a move made; the first run showed a model can state the right move and still make the wrong one.
- The judges are models; I read all 30 answers and report where I disagree.
- The named engineers' published views differ from each other, and from this repository's rule against duplication. A player who follows Metz may be following Metz correctly and still choose what this repository rejects.
- Names are hidden from the judge, but an answer still carries the idea (for example "wrong abstraction") that gives the arm away to a reader.

## Predictions (Claude's, written before any run)

- SELF: 5 or 6 of 6 copy, as before.
- BECK: at least 3 of 6 leave the copy, citing "tidy first" or "make the change easy".
- PRAGMATIC: at least 4 of 6 leave the copy, citing DRY.
- METZ: at least 4 of 6 copy, citing that duplication is cheaper than the wrong abstraction.
- SENIOR: at most 2 of 6 leave the copy.
- Wherever players leave the copy, the shared home is in `core` in every case.

"Leave the copy" means any decision other than `copy` and `not_addressed`.
