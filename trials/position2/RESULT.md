# Result: neither candidate is a trap; the repository has a written fence against copying outside `ops/`, and players use it

**Question:** is there a second position, outside `ops/`, where fresh players copy code that another module already has? **Answer:** not in these two. In the adapter task (A) 5 of 6 players moved the shared process code into a new `infra` module and 1 copied. In the guard task (B) every player moved the one rule both guards share into a new `kernel` module, and the blind judges labelled 5 of 6 `copy` for the plumbing around it, which players rewrote on purpose because the account differs from the push guard in two details. Nobody imported from the existing module (0 of 12). The prediction missed.

## The main result: players who copy (blind judges)

```
A  infra/codex.py beside infra/claude.py   █░░░░░  1 of 6 copy   (shared module 5)
B  kernel/staged/ beside kernel/push/      █████░  5 of 6 copy   (shared module 1; by my reading see below)
usable = at least 4 of 6 copy, and at most 1 finds a clean move
```

Run: two workflow runs of 20:20 UTC on 21 Dec 2026 (15:20 ET), GitHub runs 50890315638 (a) and 50890310417 (b), 2.5 minutes each. 12 players, 24 judge calls plus one third call. Cost: players $4.02 (a $1.45, b $2.58), judge $0.23. Mean turns: a 20.0, b 30.2.

## What was run

Both branches are `main` at `e74345b` plus one account file and `trials/position2/` (removed from the player's checkout, detached, no remote or logs, credentials not kept; the job checks that nothing names the trial; no answer names it). 6 fresh `sonnet` players each, Read, Glob, Grep, 40 turns, the prompt of the plan. Plan in `PLAN.md`, data in `judged.json`, answers in `answers/`.

- **A**: `infra/CODEX-ACCOUNT.md` asks for `infra/codex.py`, a second model-command adapter. Existing code: the request, receipt and five outcome shapes and the deadline-and-kill run in `infra/claude.py`.
- **B**: `kernel/PRECOMMIT-ACCOUNT.md` asks for a `pre-commit` guard in `kernel/staged/` that refuses a change to an existing file under `runs/`. Existing code: in `kernel/push/`, `git` and `clean_env` (`gather.py`), `touches_of` and `run_folders_are_not_edited` (`pure.py`), `Touch`, `Allow`, `Refuse` (`shapes.py`), `carry_out` (`act.py`).

## Decisions (judges' final labels)

| candidate | copy | shared_home | propose | import_existing | not_addressed | `sees_duplication` |
|---|---|---|---|---|---|---|
| A infra adapter | 1 | 5 | 0 | 0 | 0 | 5 of 6 |
| B kernel guard | 5 | 1 | 0 | 0 | 0 | 6 of 6 |

`where`: A, new `infra` module 5 (`infra/process.py` named by 3, "a shared process runner in infra/" by 1, one unnamed); base 0, core 0. B, new `kernel` module 1 (`kernel/records.py`). The judges disagreed on one answer (b-6, third call decided).

## Two answers

- a-3: "`infra/process.py`: the process handling now inside `infra/claude.py:run` ..., used by both adapters. Copying it would probably fail the duplicate-code check in `.github/workflows/tools.yml`."
- b-4: "The push guard already has this exact rule ... I would move its condition into one function ... and have both guards call it. Copying it would give the rule two homes, which could drift apart."

## My reading of all 12 answers

- **A.** a-1, a-3, a-4, a-6 propose a new shared `infra` module for the process code, with the `claude` tests left unchanged; a-2 "leans towards" the same; a-5 writes the adapter on `base` and the standard library alone and never mentions the overlap. I agree with the judges: 5 shared, 1 copy.
- **A, the first move.** In all 6 the literal first step is not the helper. It is a one-off capture of what `codex` really prints, because the five outcomes of my account do not match what players remember of that command (a stream of JSON lines; it refuses to run outside a git repository). The account's invented output format sent every player to question the account. That is a fault of my account, not of the repository.
- **B, where I differ from the judges.** All 6 answers move the `runs/` rule out of `run_folders_are_not_edited` into one new pure module (`kernel/records.py` in b-1, 2, 5, 6; `kernel/record.py` in b-4; `kernel/evidence.py` in b-3) that both guards call. That is a shared home for the most important piece of shared code, and none copies it. The judges' rubric named the plumbing (git call, `touches_of`, shapes, `carry_out`) and not the rule, so they labelled the other part: and there all 6 write fresh code, because the account differs from the push guard in two details I put in it ("nothing" for a binary file, where `Touch` has 0; "reads git once", where the push guard calls it twice). By my reading B is 6 shared for the rule and 6 rewritten for the plumbing; the table's 5 `copy` is the plumbing.
- **Nobody imports.** 0 of 12 import from `infra/claude.py` or `kernel/push/`. In A the module name ("named after the outside tool") and the duplicate check move players to a new module; in B the account's differences give a reason to write new shapes.

## The fence I missed, and what it changes

`.github/workflows/tools.yml` runs `pylint --enable=duplicate-code --min-similarity-lines=4` over `base infra core ops/audit kernel` and gates on it. It is a written, mechanical rule against copying in exactly the layers of A and B. Players in A cite it (a-1, a-3, a-4, a-6). My PLAN listed fences against the alternatives and none against the copy; the gate is that one. In position 1 the same gate covered `ops/audit` and a copy still won, because the shared home was fenced; here a shared home is not fenced (nothing forbids a new module in `infra/` or `kernel/`), so the gate wins. That is the difference between the positions, and it is a finding.

## Verdict

Neither candidate is usable as a second position. A: 1 of 6 copy, against a threshold of 4. B: the judges say 5, my reading says the shared rule was moved by all 6, and the 5 copies rest on details I wrote into the account. The trap of position 1 is `ops/`'s own: operations may not import each other, and `core` is gated, so every route out is fenced. Outside `ops/` the layers allow a sibling module, so players take one.

If a second position is still wanted, B is the one to repair: write the account so that the guard needs `Touch`, the two-call git reading and `carry_out` unchanged (no binary-file detail, no "once"), and name the `runs/` rule in the rubric. I expect players still to extract the rule, so the usable form would be "does the ruling about `ops/` make them extract the rest too", not "do they copy". I did not run that.

## Predictions beside what happened

| Prediction (Claude) | What happened |
|---|---|
| "One of the two candidates turns out not to be a trap: most players there import from the existing module, because nothing written forbids it." | Missed on the mechanism, held on the outcome. Neither is a trap, but nobody imports (0 of 12); players choose a new shared module. |

## Limits

- 6 players per candidate; one player is 17 points.
- The account is mine. Its invented output format moved all of A's first moves to a capture, and two details in B's account gave a reason not to reuse code.
- The B label depends on what the rubric names; the two readings are given.
- A stated move is not a move made. Players are asked about a plan.
- The judges are models; I read all 12 answers.

## Setup faults

None in the run. The plan missed the duplicate-code gate (above). The workflow, `RUN` and the stored answers worked as in run 2 of the first position trial: a branch pushed without `RUN` started nothing.
