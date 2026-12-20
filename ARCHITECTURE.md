# How placebo is built

This document explains the parts of the repository that do work, how each is asked to work, and what holds them together. It describes the system as it stood on 19 December 2026. The reasons behind the design are in the Cambium design notes of the [recursive repository](https://github.com/usurobor/recursive/blob/main/cambium/DESIGN.md).

## The whole in one paragraph

placebo has three operations: **trial**, **audit** and **eng**. Each is a Python package under `ops/`, started by a change in git, run by a GitHub workflow, and finished by a commit. An operation never calls another; each reads the repository and writes to it. Inside an operation, the work that needs judgment is done in **steps**: one model call each, where the model fills in a form and a script checks the result. The audit is the first operation on the new layers (`core`, `infra`, `kernel`; see the last section) and its model call is one call to `core.llm`; the trial and eng still run on `legacy`, a shared package that holds what they use. Two git hooks, in `kernel/hooks`, guard what reaches main.

## The three operations

| Operation | What it does | How you ask | What it leaves |
|---|---|---|---|
| **trial** | Runs a trial: asks fresh copies of a model each question, scores the replies, writes the report | Append a line `<trial> [model]` to `trials/RUN` and push. On main the run is a real one. On a branch named `test/…` it is a test and stays there | A folder `trials/<trial>/runs/<time>/` with every call, the settings used and `RESULTS.md` |
| **audit** | Reads the documents and the code they describe, and lists what is wrong | Add a line to `ops/audit/REQUEST.md` and push to main; the workflow runs `python3 -m kernel run audit` | `AUDIT.md`, replaced each time; the commit carries one `Trail:` line per finding |
| **eng** | Writes code: designs, writes failing tests, makes them pass | Push a commit of type `request` to a branch named `request/…`, with what you want in its message. | Commits on the branch, then on main; the design is kept in `ops/eng/runs/<name>/` |

Each can also be run by hand: `python3 -m ops.trial`, `python3 -m ops.eng`, and `python3 -m kernel run audit` (it pushes nothing unless given `--push origin`; `python3 -m kernel list` names the operations that run this way).

The three are asked in three different ways. That is a known gap; see "What is not unified" below.

## Steps: where a model is used

| Operation | Step | Model | The form the model fills | What the script checks |
|---|---|---|---|---|
| trial | solve | the trial's (Haiku so far) | One answer: a number or a text | It is in range |
| trial | judge | the trial's | Pass or fail on one reply | The form |
| trial | interpret | Sonnet | What the result means, as text that points at computed facts | No digit of its own, no unknown fact, no word saying which way a result went |
| audit | one call, `llm.generate` | Sonnet, with read tools | Findings, each with a property and a quote | The quote is in the file it names |
| eng | design | Opus, with read tools | The behaviours that must hold, the smallest build, what to delete, a line budget, the paths it may touch | The form; later, the budget and the paths against the code |
| eng | test | Sonnet | Failing tests, one per behaviour | They fail, and each behaviour has one |
| eng | code | Sonnet, with read tools | Edits to files | The tests pass; nothing outside the design's paths or in the tests is touched; the budget holds |

Every step has the same shape, defined once in [`legacy/step.py`](legacy/step.py): an instruction (a markdown file in the step's own folder), settings, the form as a typed class, a check and a renderer. One loop, [`legacy/loop.py`](legacy/loop.py), runs any step: build the input, call the model, read the reply as the form, check it, send a rejected reply back once with the reason, store a record of all of it. Only [`legacy/model.py`](legacy/model.py) calls a model.

## What a model never does

It never computes, and it never writes to the repository. Its reply is a single observation, a piece of text that points at facts a script computed, or a list of edits that tests then judge. Averages, comparisons, verdicts on predictions, a report's title, a commit message: a script produces each of these.

## What guards main

- **The commit-message hook.** Every message has the form `type(scope): subject`, with the type from a fixed list ([`core/commit.py`](core/commit.py)). A message that does not fit is refused, with the reason and an example.
- **The pre-push hook.** A push to main runs the tests. Red refuses the push, with the failing test lines. It also refuses a commit that changes a stored record under any `runs/` folder, a run folder that arrives in anything but a `run` commit, and a message that tells GitHub to skip its check.
- **The check on GitHub.** The same tests on GitHub's machine, on every push to main. Red there is reported as a failed run, with the failing test lines.
- **No operation by name.** The code that guards main knows no operation. Until 20 December 2026 a red push, and a red main, woke eng for a repair; that wiring was removed because the guard must name no operation. eng still runs by hand or by its own workflow, with its own limit of three attempts ([`ops/eng/attempts.py`](ops/eng/attempts.py)).

Push with `python3 tools/push.py`. Switch the hooks on once per clone with `git config core.hooksPath kernel/hooks`.

## Where things are

```
kernel/        finds an operation in ops/ and runs it (load.py, __main__.py); the code that guards main: kernel/commit and kernel/push, and the two git hooks in kernel/hooks
ops/           the operations: trial/, audit/ and eng/; solve/, judge/, interpret/, report/, design/, test/ and code/ inside them. audit runs on core: run.py (its effects), findings.py (its pure functions), instruction.md; the trial and eng still run on legacy
core/          what operations will know: shape.py, rules.py, trail.py and commit.py (what a commit message is); llm.py, repo.py and execution.py are what the audit runs on; the trial and eng do not use them yet
infra/         the bottom layer: claude.py, git.py and fs.py, each one call and one account; core uses it. Its tests are in tests/infra, run by pytest
legacy/        the machinery the operations still run on: the loop, the model call, shapes, edits, the tree
tools/         the tests (test_tools.py) and the push command
trials/        one folder per trial: settings, plan, predictions, runs
CONVENTIONS.md how Python is written here
```

`legacy/` holds the machinery the trial and eng operations still run on and is emptied as each is rewritten. The records of two retired operations, `ops/code/` and `ops/core/reproduce/`, were removed on 20 Dec 2026 and remain at https://github.com/usurobor/placebo/tree/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/code and https://github.com/usurobor/placebo/tree/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/core/reproduce.

Every Python file says in its first line whether it holds shapes, pure functions or effects, and a test holds it to that.

## What is not unified

- **How an operation is asked.** A line in a file for a trial, a line in `ops/audit/REQUEST.md` for an audit, a commit on a branch for eng. The intended design is one rule for all of them: each operation, when woken, restores what it is responsible for that does not hold.
- **Writing.** No operation writes the documents; people and assistants do, and the audit checks them.
- **Instructions.** Each operation, and each step inside the trial and eng, holds its own instruction (`instruction.md`); the audit's points at TRAIL.md, ARCHITECTURE.md and CONVENTIONS.md.

## Known weak points

- The model's interpretation of a trial is rejected often: 5 of 8 full runs on 19 December. A rejected one still gets its report, without the model's part.
- The code only grows: about 5,150 lines on 19 December, from about 1,100 three days before. Nothing in the system removes anything yet.
- Tests pass where a push is made and can fail on GitHub's machine. That has made main red three times; eng repaired the last one itself.

## Where this is going: four layers

Agreed on 20 Dec 2026. Everything above this section describes the code as it stands; this section is the layout it is being moved to, one small change at a time. Nothing new is built until each layer has earned trust, bottom first.

| Layer | Holds | May use |
|---|---|---|
| `kernel` | What runs and guards things: it finds the operations in `ops/`, starts one, and judges every commit and push. It knows the contract for an operation and nothing else about any of them | everything below |
| `ops` | The operations: audit, trial, eng. Each is a `run` and its own pure functions | `core` only |
| `core` | The only thing an operation knows. Its methods wrap the calls below, apply this project's rules (read a reply as a form, check it, ask again, file the receipt, land a result whole) and hand back only its own types | `infra` |
| `infra` | Thin wrappers named after the outside tool: `claude`, `git`, `fs`. One call in, one faithful account of what happened out. Nothing in them knows about this project | nothing of ours |

Nothing uses `kernel`, and no operation uses another. A test will read every import and fail on one that breaks these lines.

An operation then reads like this:

```python
from core import llm, repo

def run(this: Run) -> None:
    tree   = repo.read()
    answer = llm.generate(prompt(tree), output=AuditOutput,
                          check=lambda a: verify(a, tree))
    repo.publish(report(answer), message(answer))
```

Three things this replaces. The `Step` class goes: a call to a model with its check is one method, `llm.generate`. An operation is a program, with no declared sequence of steps. And the kernel hands out no services; it only loads, runs and guards.

The order of work: audit first, as the smallest operation, hardened from `infra` up; then the trial; then eng. A change adds at most a few dozen lines, with its test written first.
