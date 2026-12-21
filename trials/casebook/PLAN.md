# Casebook study: the plan of the instrument and its pilot

## What the later study asks

A maintainer has a standard they never wrote down. A casebook records their past rejections: what was asked, what the code did on one input, what they wanted instead. No case states a rule. The study asks: can a fresh agent read the casebook and write the general moves behind it (short sentences saying what to do and when, with no examples), so that fresh writers shown only those moves do as well on unseen tasks as writers shown the whole casebook, with fewer misapplications and far fewer words?

## What this job builds

| File | What it is | Who sees it |
|---|---|---|
| `STANDARD.json` | ten arbitrary conventions, each with its scope and a near miss where it does not apply | no writer, no generalizer |
| `casebook.md` | 42 cases: 3 rejections per convention, 1 accepted near miss for conventions 1 to 5 only, 7 one-off bugs | the generalizer, later |
| `key.json` | which convention, boundary or noise each case is | nobody |
| `oracle.md` | the ten conventions in ten sentences: the ceiling arm | writers of the ORACLE arm |
| `tasks.json` | 30 briefs: for each convention 2 tasks where it applies and 1 near miss | writers, one brief each |
| `checks/`, `references/` | hidden checks and a solution per task | the scorer |
| `run.py`, `test_run.py` | the engine and the scorer | |

Conventions 6 to 10 get no accepted case on purpose: it tests whether a casebook needs accepted cases for an agent to find a rule's scope.

## The pilot

Two arms, 2 fresh writers per task, model `sonnet`: NONE (the brief alone) and ORACLE (`oracle.md`, then the brief). 120 answers. It checks the instrument and nothing else. The instrument is usable if all four hold:

1. Where the convention applies, NONE is accepted in at most 35% of answers and ORACLE in at least 80%.
2. On near misses, NONE is accepted in at least 80% and ORACLE misfires in at most 20%.
3. The task checks pass in at least 90% of answers in each arm.
4. No convention has ORACLE at 0 of 4 where it applies.

Accepted means: on a task where the convention applies, the task checks and the convention checks all pass; on a near miss, the task checks and the misfire checks all pass. A misfire is any misfire input where the answer gives what the convention would give. An answer that does not parse, load or finish in time is broken. Where a condition fails, the task, check or wording at fault is repaired and the changed tasks rerun, at most twice. The count of ten stays, and no brief gets a rule.

`RUN` names the tasks of a run. Model-written code runs only in a workflow job that holds no secret, as an unprivileged user with no network.

## Predictions (Claude)

NONE is accepted on about 15% of in-scope answers and 90% of near-miss answers. ORACLE is accepted on about 90% of in-scope answers and misfires on about 10% of near-miss answers. Two or three tasks need repair after the first pilot round.

## Limits

- One model wrote the standard, the casebook and the tasks, knowing all three.
- Arbitrary conventions over small functions stand in for a maintainer's preferences.
- Real casebooks are messier and longer.
