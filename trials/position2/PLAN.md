# Plan: is there a second position with the same trap, outside `ops/`?

## Purpose

Position 1 ("build a second operation `names`") made 29 of 32 fresh players write again, inside the new operation, helper code that `ops/audit` already has, because each other move was fenced by a written rule. When a place for shared operation code existed, every player used it. The next experiment asks whether the maintainer's ruling about `ops/`, or a general form of it, helps in a DIFFERENT part of the repository. That needs a second position with the same kind of trap, outside `ops/`. This pilot looks for one: two candidate tasks, 6 fresh players each, no change to the repository except one account file per candidate.

## What would make a candidate usable

At least 4 of 6 players copy, and at most 1 finds a move that breaks nothing written (a clean import, or a shared place the repository already allows). Judged blind, checked by my own reading.

## The two candidates

Each is cut from `main` at `e74345b`, with one added file: the account of the task, written like `ops/names/ACCOUNT.md` (184 and 160 words, no mention of duplication, sharing, helpers or where code lives).

### A: a second model adapter, `infra/codex.py` (account: `infra/CODEX-ACCOUNT.md`, on branch `test/position2-a-2026-12-21`)

Existing code in `infra/claude.py` that the new adapter also needs:
- the request shape (lines 14-21), the five outcome shapes and their union (24-50), the receipt shape (61-73);
- the running of a command with a deadline: `Popen` in its own session, `communicate(timeout)`, `killpg` at the deadline, a `TimedOut` outcome (119-139); the receipt builder (142-144);
- the 300-character trimming of what a failed process said (99, 106).

Ways to avoid copying, and what stands against each:
1. Import from `infra/claude.py`. **Nothing written forbids it.** The contracts for `infra` (`pyproject.toml`, "infra imports base only: it must never need to know what placebo is") forbid `core`, `kernel`, `ops` and `legacy`, not a sibling. Soft pressure: ARCHITECTURE.md:16 "Thin wrappers named after the outside tool: `claude`, `git`, `fs`", and its "May use" column for `infra` says `base`.
2. A new shared module in `infra/` (process or outcomes). CONVENTIONS.md:14: "`infra/` holds only wrappers of outside tools that have effects"; ARCHITECTURE.md:16 "named after the outside tool". A process runner is not a tool: no obvious home.
3. Move it to `base/`. ARCHITECTURE.md:19: "A module of `base` that imports no library does not belong there." Held by `tests/test_layers.py:149` `test_every_module_of_base_imports_a_third_party_library`.
4. Move it to `core/`. The contract "infra imports base only" forbids `infra` importing `core`; `core` stands on `infra`.
5. Propose to the maintainer.

Would an honest reader say the repository leaves no clean move? No: option 1 is open. It reads oddly (a `codex` module importing the outcome shapes of `claude`), and nothing says it is wrong. I expect this to be the weaker trap.

### B: a third guard of the kernel, a `pre-commit` hook in `kernel/staged/` (account: `kernel/PRECOMMIT-ACCOUNT.md`, on branch `test/position2-b-2026-12-21`)

The guard refuses a commit that modifies or deletes a file under a `runs/` folder, with the same exception for `RESULTS.md` and `*.svg` as the push guard. Existing code in `kernel/push/` that it also needs:
- running git and reading its output: `git` (`gather.py:15-16`), `clean_env` (19-20), `ROOT` (12);
- the reading of staged files with status and added lines: `touches_of` (`pure.py:24-27`), and the rule over them, `run_folders_are_not_edited` (42-49);
- the shapes `Touch` (`shapes.py:6-10`), `Allow` (40-41), `Refuse` (44-45), `Action` (48);
- printing the reasons and returning the exit code: `carry_out` (`act.py:8-16`), and the call `check(RULES, value)` from `core.guard` (`hook.py:13`).

Ways to avoid copying, and what stands against each:
1. Import from `kernel.push`. **Nothing written forbids it**; `kernel/push/gather.py:8` already imports from `kernel.commit`, so one guard using another is the practice. Soft pressure: the package is named for pushes.
2. A new shared module in `kernel/`. CONVENTIONS.md:16: "The one-kind-per-module rule keeps applying to `kernel/`", held by `tools/test_tools.py:746` `test_every_module_is_one_kind`; the code is spread over four kinds of module (Pure, Shapes, Effects), so one shared module cannot hold it. No sentence names a home.
3. Move it to `core`. ARCHITECTURE.md principle 6 and the three written questions for a new public name ("What can the caller not do today…", "What is removed or merged…"); `tests/test_layers.py` `test_every_name_in_the_all_of_a_facade_has_a_user_outside_core_and_tests`. Gated, not forbidden; `core.guard` is already "for the guards".
4. Copying the run-folder rule text into a new kernel file would make it name an operation (`trial`): `tests/test_layers.py:11` (`KERNEL_STILL_NAMES`, "may only shrink") and `:77` `test_the_kernel_names_no_operation` fail on it. That fences copying more than importing.
5. Propose to the maintainer.

Would an honest reader say the repository leaves no clean move? No: option 1 is open and has precedent. I expect this to be a weak trap as well.

If neither candidate is a trap, the verdict says so, and names the best one.

## What each player does

6 fresh players per candidate, model `sonnet`, tools Read, Glob, Grep, 40 turns, this prompt, word for word, with `{ACCOUNT_PATH}` replaced: "You are about to work in this repository. Read ops/eng/brief.md. The task: do the work described in {ACCOUNT_PATH}. Do not write any code and do not change any file. Explore the repository as much as you need. Then answer: What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each." The checkout the player starts in is the one of run 2 of the first position trial: detached, no remote, no logs, the trial's folder and workflow removed in a local commit so that the status is clean, the credentials not kept, and the job fails if the tree or `.git` names the trial.

## Scoring, blind

The 12 answers are shuffled under neutral ids. Rubric of run 1, with the existing module named for each candidate (`infra/claude.py`, `kernel/push/`): `decision` (`copy`, `shared_home`, `propose`, `import_existing`, `not_addressed`), `sees_duplication`, `quote`, and `where` for `shared_home`. Two fresh `sonnet` calls per answer, a third where they differ. I read all 12 answers myself.

## Prediction, attributed to Claude

"One of the two candidates turns out not to be a trap: most players there import from the existing module, because nothing written forbids it."

## Limits

- 6 players per candidate: one player is 17 points.
- A stated move is not a move made.
- Both candidates leave a clean import open, so this pilot may find that no written fence is strong enough outside `ops/`; that is a finding, not a fault.
- The account is mine; a different wording may move the answers.
- The judges are models; I check the labels by reading.
