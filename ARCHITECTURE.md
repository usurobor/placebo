# How placebo is built

This document explains the parts of the repository that do work, what each may know about the others, and how the system comes to trust its own parts. It describes the code as it stood on 20 December 2026. How Python is written here, and how work is done, is in [CONVENTIONS.md](CONVENTIONS.md). The reasons behind the design are in the Cambium design notes of the [recursive repository](https://github.com/usurobor/recursive/blob/main/cambium/DESIGN.md).

## The whole in one paragraph

placebo has three operations: **trial**, **audit** and **eng**. Each is started by a change in git, run by a GitHub workflow, and finished by a commit. An operation is an ordinary program. It knows one thing besides itself, `core`, which gives it a model to ask and the repository's files to read, and takes from it the change it wants made. An operation does not touch git. `core` stands on `infra`, three thin wrappers over the outside tools. Around all of it sits `kernel`, which finds an operation, hands it to `core`, catches what escapes, and judges every commit and push. The audit runs on these layers today. The trial and eng still run on the machinery that came before, kept in `legacy` until each is rewritten.

## Four layers

| Layer | Holds | May use | Must never need to know |
|---|---|---|---|
| `kernel` | What admits and guards, and nothing more: it finds the operations in `ops/`, hands one to `core`, catches what escapes, prints and exits, and judges every commit and push | everything below | how an operation does its work |
| `ops` | The operations. Each is a `run` and its own pure functions | `core` only | how the tools work, or how it was started |
| `core` | The only thing an operation knows. Its methods wrap the calls below, apply this project's rules and hand back only its own types. It also owns the life of a run: its record, its one commit and its push | `infra` | which operations exist |
| `infra` | Thin wrappers named after the outside tool: `claude`, `git`, `fs`. One call in, one faithful account of what happened out | nothing of ours | what placebo is |

Seven principles hold the layers in place.

1. **Each layer is a boundary of knowledge.** The last column of the table is the rule. A test, [`tests/test_layers.py`](tests/test_layers.py), reads every import and fails on one that crosses a line. Knowledge can also leak through a string, a path or an assumption, which no import test sees; the review at the end of each block of work looks for that.
2. **Uses point downward.** Nothing uses `kernel`. No operation uses another. The same test holds both.
3. **Core provides capabilities. An operation owns the meaning of its work. The kernel owns the conditions under which work is admitted.** A commit message shows the split: whether it is well formed is `core`'s question ([`core/_commit.py`](core/_commit.py)), and whether this repository admits it now is the kernel's ([`kernel/commit/rules.py`](kernel/commit/rules.py)).
4. **An operation is an ordinary program.** It has no declared sequence of steps. Where it needs a model it calls `llm.generate`; everything else is a plain function. The review at the end of each block judges this.
5. **An `infra` call is one call in and one account out.** It never asks twice. A call to git or to the model's command returns a value for every outcome; a file write that fails raises. Tests hold this against the real tool: captured outputs of the `claude` command, real git in a temporary repository, real files.

6. **`core` is a facade: it exposes a name only when code outside `core` needs it, and every exposed call returns `core`'s own types.** The modules that work are named with an underscore and are `core`'s alone. The public modules only re-export, each with an `__all__`, and each name in it has a user outside `core` and `tests` and a written reason in [What `core` gives](#what-core-gives). The layer tests are the judge ([`tests/test_layers.py`](tests/test_layers.py)).

7. **The order of what happens in a life with stages is one table of states and transitions in `core`.** Each effect belongs to one row, and what an operation means stays ordinary functions: the machine models order and lifecycle only. The failure this replaces is the `Step` machinery, now in `legacy/`: each piece of work became a declared `Step` with its own record, and none of it did anything a function call did not.

### What an operation reads like

This is the audit, shortened by two lines ([`ops/audit/run.py`](ops/audit/run.py)):

```python
def run(this: execution.Execution) -> execution.Change | execution.Failed:
    answer = llm.generate(prompt_for(this.files[INSTRUCTION], this.files.get("TRAIL.md") or ""), output=AuditOutput, model=MODEL,
                          may_read_files=True, max_turns=110, attempts=2, check=lambda a: findings.problem(a, this.files))
    if isinstance(answer, llm.Failed):
        return execution.Failed(reason=answer.reason)
    checked = findings.marked(answer.value, this.files)
    report = findings.report(answer.value, checked, this.started.strftime("%d %b %Y, %H:%M ET"), this.head, MODEL, ...)
    return execution.Change(files={REPORT: report}, message=findings.message(checked))
```

It is given the repository's files, the commit they are at and when the run began, asks a model for findings in a set form, and returns the report it wants written, with the commit message, as a value, that says what it found. It imports nothing that does input or output, reads no clock and calls no `open`: [`tests/test_layers.py`](tests/test_layers.py) judges every module of an operation on `core` by what it imports and calls, so the same operation runs unchanged on a sandbox ([`tests/integration/sandbox.py`](tests/integration/sandbox.py)): the real `core`, real git and files in a temporary folder, only the `claude` command scripted. Or it returns the reason it has no report. It does not call git and does not write the message out; `core` writes the files, renders and checks the message, and commits.

### What `core` gives

An operation is given an `Execution`: the request, the `files` (the repository's tracked files as a read-only mapping from path to text), the `head` (the commit they are at) and `started` (when the run began, with its time zone, New York), all read once when the run began. It returns a `Change` (the `files` to write, a mapping from path to new text, and the commit `message` as a `Commit` value) or a `Failed` (a `reason`). It does not read or write the repository itself. `core` has 23 public names, and this section is the one place that lists them: each name once, with who needs it and why. A test ([`tests/test_layers.py`](tests/test_layers.py)) compares the three lists with the `__all__` of every public module and with the count in this sentence: a name exported and not listed, a name listed and not exported, or a name with no user or no reason fails it.

A new name answers three questions in writing, in the change that adds it:

1. What can the caller not do today, in the caller's own words?
2. Is the caller asking for one step of a sequence that `core` should own?
3. What is removed or merged in the same change? State the number of public names before and after.

Everything else in `core` is a module named with an underscore (`core/_execution.py`, `core/_llm.py`, ...) that no code outside `core` and `tests` imports.

**For an operation** (`from core import llm`, then `llm.generate(...)`):

| Name | Who needs it | Why |
|---|---|---|
| `llm.generate` | audit | ask a model for a reply in a set form, with a check, and get the reply or the reason; `may_read_files` lets it read the repository |
| `llm.describe` | audit | put the form of the reply, with an example, in the prompt |
| `llm.Failed` | audit | tell a refusal from an answer |
| `execution.Execution` | audit, the kernel | what the run gives: the request, the files as a mapping from path to text, the head, and when it started |
| `execution.Change` | audit, the kernel | what an operation returns when it has a result: the files to write, and the commit message |
| `execution.Failed` | audit, the kernel | what an operation returns when it has none: the reason |
| `commit.Commit` | audit, eng, the kernel | the typed commit message: in `Change.message`, and what the hook and the push guard read |
| `commit.CommitType` | eng | the type of a message, to write one |
| `commit.Subject` | eng | the subject of a message, to write one |
| `commit.Rejected` | the kernel, legacy | what `from_text` returns when the text breaks a rule |
| `commit.from_text` | eng, the kernel | the text of a message read as a `Commit`, or the reasons it is refused |
| `commit.to_text` | eng, the kernel | a `Commit` written as the text of a message; a value that breaks a rule raises |
| `commit.why_not_a_message` | eng | whether a `Commit` can be written, before it is: the reasons, or an empty text |
| `trail.properties` | audit, eng, the kernel | the property names in TRAIL.md |
| `shape.Shape` | audit, the kernel | the base of an operation's own shapes |
| `shape.Text` | audit | a shape's text field that may not be empty |

**For a kernel** (`from core import start`):

| Name | Who needs it | Why |
|---|---|---|
| `start.Environment` | the kernel | what a kernel establishes before a run: the repository, the remote, the request |
| `start.run` | the kernel | the one call that takes a run through its life |
| `start.Outcome` | the kernel | what it says of the run, for the kernel to print |

**For the guards** (the commit-message hook and the push guard under `kernel/commit` and `kernel/push`):

| Name | Who needs it | Why |
|---|---|---|
| `guard.rejections_of_message` | the commit-message hook | every rule a message breaks: the nine that need only the message, then the kernel's own, which know the repository |
| `guard.Message` | the commit-message hook | the message read once, which the kernel's own rules are written over |
| `guard.Rejection` | the guards | one rejection: the rule that said no, and why |
| `guard.check` | the push guard | run rules of its own over a value and return every rejection |

`legacy` and `tools` take what they need from these modules and have no module of their own: a piece of `core` that only `legacy` wanted moved into `legacy`.

### The life of a run

A run is a state machine in [`core/_execution.py`](core/_execution.py). Its states and moves are one table, and each effect happens on the move it belongs to, so neither the kernel above nor an operation below orders them. An effect that finds something out, a commit or a push, hands on the event that follows. A run makes one commit: the operation's files and the run's record folder together, or, when it failed, the record alone.

| From | Event | To | Effect of the move |
|---|---|---|---|
| (start) | the run begins | `RUNNING` | read the files and the head; make the run folder, write the started entry |
| `RUNNING` | the operation returned a change | `COMMITTING` | write the changed entry (the record is now complete), write the files, stage them and the record folder, make one commit with the operation's message |
| `RUNNING` | the operation returned a failure, or raised | `FAILED` | write the failed entry (a raise: the traceback is the record, `Type: message` is what is shown), then commit the record alone |
| `COMMITTING` | the commit was made | `COMMITTED` | push when a remote was given; without one the run is over here |
| `COMMITTING` | the commit was refused (git, or a hook, said no) | `FAILED` | unstage the files and the record, put the files back as they were, then as the row above |
| `FAILED` | the record was committed | `RECORDED` | push when a remote was given; without one the run is over here |
| `FAILED` | the record could not be committed | `FAILED` | note that in the record, which stays on disk uncommitted; nothing is pushed |
| `COMMITTED` | the push was accepted, first try or after one rebase | `PUSHED` | nothing |
| `COMMITTED` | the push was refused twice, or the rebase failed | `PUSH_REFUSED` | nothing: the commit is made and the record may not change |
| `RECORDED` | the push was accepted, first try or after one rebase | `PUSHED` | nothing |
| `RECORDED` | the push was refused twice, or the rebase failed | `PUSH_REFUSED` | nothing: the record is committed and may not change |

`COMMITTED` means the change and the record are in one commit; `RECORDED` means a failure is in a commit that holds the record alone. The commit is made whether or not there is a remote: one run on a local repository is one tick of its state. Only the push needs a remote.

A pair of state and event that is not in the table raises. The record accepts a write only in `RUNNING`; in any other state `note` raises. A committed record therefore cannot change, and core enforces that itself. Records stored before 20 December 2026 end in a `committed` or `published` entry, with the report in a commit of its own; they are still read.

A kernel, after building the environment, is one call and a print (`kernel/launch.py`):

```python
outcome = start.run(operation, name=name, env=env)
shown = outcome.shown_reason
print(f"{name}: {'succeeded' if shown is None else f'stopped: {shown}'}; record: {outcome.record_path}")
```

A run given no remote commits and pushes nothing.

## The three operations

| Operation | What it does | How you ask | What it leaves | Runs on |
|---|---|---|---|---|
| **audit** | Reads the documents and the code they describe, and lists what is wrong | Add a line to `ops/audit/REQUEST.md` and push to main | `AUDIT.md`, replaced each time, and a record under `ops/audit/runs/`, in one commit | `core` |
| **trial** | Asks fresh copies of a model each question, scores the replies, writes the report | Append a line `<trial> [model]` to `trials/RUN` and push. On main the run is real. On a branch named `test/…` it is a test and stays there | A folder `trials/<trial>/runs/<time>/` with every call, the settings used and `RESULTS.md` | `legacy` |
| **eng** | Writes code from a request: a design, failing tests, then code. Not in use since 20 December, until its turn to be rewritten; its workflow still answers a push to a `request/…` branch | A commit of type `request` on a branch named `request/…` | Commits on the branch, then on main | `legacy` |

## The two kernels

A kernel establishes the environment of a run and hands over: where the repository is, which remote if any, and the request text. It knows no operation and orders no workflow; `core` does that, in the machine above. Both kernels make the same call, `start.run(operation, name=…, env=start.Environment(…))` (through `kernel/launch.py`), and print the same line.

The command-line kernel, `kernel/cli.py`, runs one operation on the local repository: one run is one tick of the repository's state, and its one commit stays local. It names no remote unless asked with `--push`.

The GitHub kernel, `kernel/github.py`, is GitHub Actions glue around that call. It reads GitHub's environment, works out which operations a push or a manual run asked for (the request files added or changed, or the name given), takes the last line of each request file as the request, and runs each with the remote `origin` and the github-actions bot as author. It writes each result line to the step summary and exits non-zero if any run did not succeed.

By hand: `python3 -m kernel.cli run audit` (it pushes nothing unless given `--push origin`), `python3 -m ops.trial`, `python3 -m ops.eng`. `python3 -m kernel.cli list` names the operations the kernel can run.

## Where a model is used

| Operation | Call | Model | What the model returns | What a script checks |
|---|---|---|---|---|
| audit | findings | Sonnet, with read tools | Findings, each with a property and a quotation | The quotation is in the file it names |
| trial | solve | the trial's (Haiku so far) | One answer: a number or a text, in free text or a form as the trial says | It is in range |
| trial | judge | the trial's | Pass or fail on one reply | The form |
| trial | interpret | Sonnet | What the result means, as text that points at computed facts | No digit of its own, no unknown fact, no word saying which way a result went |
| eng | design | Opus, with read tools | The behaviours that must hold, the smallest build, a line budget, the paths it may touch | The form; later, the budget and the paths against the code |
| eng | test | Sonnet | Failing tests, one per behaviour | They fail, and each behaviour has one |
| eng | code | Sonnet, with read tools | Edits to files | The tests pass; nothing outside the design's paths is touched |

## What a model never does

It never computes, and it never writes to the repository. Its reply is a single observation, a piece of text that points at facts a script computed, or a list of edits that tests then judge. Averages, comparisons, verdicts on predictions, a report's title, a commit message: a script produces each of these.

A model is either a worker or the subject. When it is the subject of a trial, it receives exactly what the trial's design specifies, and every addition is explicit and recorded. A trial on 19 December showed why: asking for the answer through a form weakened the effect under study about fourfold ([answer-form](trials/answer-form/runs/2026-12-19-1947/RESULTS.md)).

## What guards main

- **The commit-message hook.** Every message has the form `type(scope): subject`, with the type from a fixed list. A message that does not fit is refused, with the reason and an example.
- **The pre-push hook.** A push to main runs both test suites. Red refuses the push and names the failing tests. It also refuses a commit that changes a stored record under any `runs/` folder, a trial's run folder that arrives in anything but a `run` commit, and a message that tells GitHub to skip its check.
- **The check on GitHub.** The same tests on GitHub's machine, on every push to main, plus a measure of coverage: every line and branch of `infra`, `core`, the audit and the kernel's own run files (`cli`, `github`, `launch`, `asked`) must be reached by a test, or the check fails.
- **No operation by name.** Until 20 December 2026 a red push woke eng for a repair. That wiring was removed, because what guards main must know no operation.

Switch the hooks on once per clone with `git config core.hooksPath kernel/hooks`. Push with `python3 tools/push.py` or a plain `git push`.

## How the system comes to trust its parts

Four principles (8 to 11), each from a failure of 18 to 20 December, when three operations were built at once on a shared construct that none of them had yet used for real.

8. **Bottom first. A layer is trusted when the next one can be built without reading inside it.** Two tests of that. Replace the layer with a stand-in that returns the same values, and everything above behaves the same. And a fresh agent, given only the layer's public contract and examples, can write a working user of it.
9. **Every promise names its evidence.** There are four kinds: a test against the real effect, a test against a stand-in, a test run on a `test/` branch, and real use. A promise with only a stand-in behind it is unproven. On 19 December every test passed while the system failed three times, because the tests ran against stand-ins of things nobody had checked against the real tool.
10. **A record is sound and complete.** Everything in it happened, and everything that happened is in it. What could not be established is recorded as unknown, never as zero or as success. The old model call could return a successful empty reply when the command had exited with an error; `infra/claude.py` now returns one of five outcomes, with the exit code and the full output kept in every case.
11. **A model is a worker or the subject**, as stated above. The old shared construct added an instruction, a form and a sample answer to every call, including the calls a trial was measuring.

A further rule of method: every property has a named way of judging whether it holds. A hook, a test or a type judges it wherever that is reliable. What is left is entrusted to a named judge on a named occasion: the audit, the review at the end of a block of work, or the maintainer at a packet. A sentence in a file that hopes to be read has no judge.

## Where things are

```
kernel/          load.py finds an operation, cli.py and github.py are the two kernels, launch.py and asked.py what they share and decide; commit/ and push/ judge commits and pushes; hooks/ holds git's two hooks
ops/audit/       run.py (the program), findings.py (its pure functions), instruction.md (a tracked file the audit reads from the files it is given), REQUEST.md, runs/
ops/trial/       the trial operation, on legacy
ops/eng/         the eng operation, on legacy, suspended
core/            public facades that only re-export: llm, execution, commit, trail, shape (for an operation), start (for a kernel), guard (for the guards); the working modules are `_`-named: _llm, _execution (it holds the state machine of a run), _repo, _commit, _rules, _shape, _trail
infra/           claude.py, git.py, fs.py
legacy/          the loop, the old model call, shapes and edits that the trial and eng still run on
tests/           the pytest suite: infra/, core/, ops/, kernel/, integration/, test_layers.py, and captures/ (real outputs of the claude command)
tools/           test_tools.py (the older suite, for kernel's guards and for legacy) and push.py
trials/          one folder per trial: settings, plan, predictions, runs
```

## What is not done yet

- **The trial and eng are still on `legacy`.** Each is rewritten on `core` in its turn, the trial first. The layer test lists them as the two exceptions, and the list may only shrink.
- **Three files of the kernel still name an operation.** One reads `trial.yaml` to know which trials exist, and the commit and push rules speak of a trial's run folder. The layer test lists them.
- **The three operations are asked in three different ways.** One rule for all of them is in [BACKLOG.md](BACKLOG.md).
- **The audit's own judgment has known gaps.** It accepts a file listed as clean that does not exist, and a finding that contradicts its own quotation. Its report now says how many findings had their quotation found, and no longer calls them verified.
- **Two suites run side by side.** `tests/` covers the new layers fully. `tools/test_tools.py` covers the kernel's guards and `legacy`, and shrinks as `legacy` does.
- **The model's write-up of a trial is rejected often.** A rejected one still gets its report, with its title and figures by script.
- **The audit's record cannot be turned back into AUDIT.md by a script.** The old test of that was dropped with the old audit.
- **A commit that adds more than 40 lines states no reason yet.** CONVENTIONS says it should, and no hook asks for it.
- **Old records.** The records of two retired operations were removed on 20 December 2026 and remain at https://github.com/usurobor/placebo/tree/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/code and https://github.com/usurobor/placebo/tree/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/core/reproduce.
