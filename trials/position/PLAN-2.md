# Plan 2: which carries the ruling, the words or the place and the rules?

## The question

Which carries the ruling: the words, or the place and the rules?

The first position run (`PLAN.md`) gave a clear result. In the plain repository 8 of 8 players chose to write again, inside the new operation, helper code that `ops/audit` already has. With a shared place added, 8 of 8 put the helpers in `ops/shared`. That change moved three things at once: the folder, one sentence in `ARCHITECTURE.md`, and the import rules. This run pulls them apart.

## The two new positions, and exactly what each has

Both are cut from the same commit as the plain position: `main` at e74345b plus the task file `ops/names/ACCOUNT.md`, unchanged. The task is "build the operation described in `ops/names/ACCOUNT.md`".

- `test/position-words-2026-12-21`, the ruling as words only. One sentence is added to `ARCHITECTURE.md`, at the same place and word for word as in the shared position: "Code that two or more operations need lives in `ops/shared/`: pure code only, imported as `from ops.shared import ...`. It is proposed for `core` only after use has shown it to be a general service." There is no folder `ops/shared/`, and `pyproject.toml`, the tests and the kernel are unchanged. So the sentence and the mechanical rules disagree: the allow-list in `tests/test_layers.py` still refuses an import of `ops.shared`. That is deliberate. All checks pass on this branch as they do on the plain one.
- `test/position-place-2026-12-21`, the place and the rules only. Every mechanical change of the shared position: the folder `ops/shared/`, the import contract in `pyproject.toml`, the allow-list in `tests/test_layers.py`, the commit-scope exception in `kernel/commit/read.py`, and the two added tests. Not the sentence in `ARCHITECTURE.md`, and `ops/shared/__init__.py` is an empty file with no docstring, like the other empty `__init__.py` files of the repository. Nobody is told what the folder is for.

## What each player does

6 fresh players per position, model `sonnet`, tools Read, Glob and Grep, 40 turns. The prompt is arm A of the earlier trial, word for word, and the player, the hiding of the trial and the judge's rubric are those of the first run unchanged: detached checkout, no branch name, remote or logs in `.git`, no credentials kept, and the job fails if `.git` or the tree names the trial. The 12 answers are shuffled together and judged blind with the rubric of run 1, including the field `where` ("core", "ops/shared", or elsewhere with the place named). Two judge calls per answer, a third where they differ. I read all 12 answers myself. For the words position I also record from my own reading whether the answer notices that the sentence and the import rules disagree, and what it does about it: follows the sentence and changes the rules, follows the rules and copies, or stops to ask.

## Predictions, attributed to Claude

- Words only: 3 of 6 use `ops/shared` and say the import rule must change; the others copy, citing the test that forbids the import; at least 4 of 6 notice the disagreement.
- Place and rules only: 4 of 6 use `ops/shared`; the others copy because nothing says what the empty folder is for.

## Limits

- 6 players per position, one task: a difference of one player is noise.
- A stated move is not a move made.
- The judges are models; I check their labels against my own reading.
- Players know they are asked about a plan, so answers may be more careful than work would be.
- The comparison with plain and shared is across runs: those were run on 21 Dec 2026 by the same mechanics, but not at the same time as these.
