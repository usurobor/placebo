# How placebo is built

This document explains the parts of the repository that do work, what each may know about the others, and how the system comes to trust its own parts. It describes the code as it stood on 21 December 2026. How Python is written here, and how work is done, is in [CONVENTIONS.md](CONVENTIONS.md). The reasons behind the design are in the Cambium design notes of the [recursive repository](https://github.com/usurobor/recursive/blob/main/cambium/DESIGN.md).

## The whole in one paragraph

placebo has three operations: **trial**, **audit** and **eng**. Each is asked for by a change in git, run by a GitHub workflow, and answered by a commit. An operation is an ordinary program. It knows one thing besides itself, `core`, which gives it a model to ask, the repository's files to read and one way to change a file. An operation does not touch git. `core` stands on `infra`, three thin wrappers over the outside tools, and both stand on `base`, which wraps the libraries that have no effects. Around all of it sits `kernel`, which establishes the environment, wakes the machine in `core`, prints what came of it, and judges every commit and push. The audit runs on these layers today. The trial and eng still run on the machinery that came before, kept in `legacy` until each is rewritten.

## Five layers

| Layer | Holds | May use | Must never need to know |
|---|---|---|---|
| `kernel` | What admits and guards, and nothing more: it establishes the environment, wakes the machine in `core` with a way to load the operations in `ops/`, catches what escapes, prints and exits, and judges every commit and push | everything below | how an operation does its work |
| `ops` | The operations. Each is a `run` and its own pure functions | `core` only | how the tools work, or how it was started |
| `core` | The only thing an operation knows. Its methods wrap the calls below, apply this project's rules and hand back only its own types. It also owns the life around a run: finding the next request in git, the run's record, its one commit and its push | `infra`, `base` | which operations exist |
| `infra` | Thin wrappers named after the outside tool: `claude`, `git`, `fs`. One call in, one faithful account of what happened out | `base` | what placebo is |
| `base` | Wrappers of the third-party libraries that have no effects: `shape` (pydantic) and `template` (jinja2). The one frozen, strict `Shape` and the few things a shape needs, under names of ours | the standard library and the library it wraps | placebo, any tool, or any layer above |

`infra` wraps tools that have effects (a process, a file, the network) and gives a faithful account of each call. `base` wraps libraries that have none, so that no other layer imports a third-party library: a library is replaced in one place, and a layer above sets up no base class of its own. A module of `base` that imports no library does not belong there.

Seven principles hold the layers in place.

1. **Each layer is a boundary of knowledge.** The last column of the table is the rule. [import-linter](https://import-linter.readthedocs.io/), configured in [`pyproject.toml`](pyproject.toml), reads every import and fails on one that crosses a line. Knowledge can also leak through a string, a path or an assumption, which no import test sees; the review at the end of each block of work looks for that.
2. **Uses point downward.** Nothing uses `kernel`. No operation uses another. The same contracts hold both. Code that two or more operations need lives in `ops/shared/`: pure code only, imported as `from ops.shared import ...`. It is proposed for `core` only after use has shown it to be a general service.
3. **Core provides capabilities. An operation owns the meaning of its work. The kernel owns the conditions under which work is admitted.** A commit message shows the split: whether it is well formed is `core`'s question ([`core/_commit.py`](core/_commit.py)), and whether this repository admits it now is the kernel's ([`kernel/commit/rules.py`](kernel/commit/rules.py)).
4. **An operation is an ordinary program.** It has no declared sequence of steps. Where it needs a model it calls `llm.generate`; everything else is a plain function. The review at the end of each block judges this.
5. **An `infra` call is one call in and one account out.** It never asks twice. A call to git or to the model's command returns a value for every outcome; a file write that fails raises. Tests hold this against the real tool: captured outputs of the `claude` command, real git in a temporary repository, real files.

6. **`core` is a facade: it exposes a name only when code outside `core` needs it, and every exposed call returns `core`'s own types.** The modules that work are named with an underscore and are `core`'s alone. The public modules only re-export, each with an `__all__`, and each name in it has a user outside `core` and `tests` and a written reason in [What `core` gives](#what-core-gives). The judges are import-linter (underscore modules), ruff (a name in `__all__` exists), mypy (code outside `core` takes only the names in `__all__`) and the layer tests ([`tests/test_layers.py`](tests/test_layers.py)) for the rest.

7. **The order of what happens in a life with stages is one table of states and transitions in `core`.** Each effect belongs to one row, and what an operation means stays ordinary functions: the machine models order and lifecycle only. The failure this replaces is the `Step` machinery, now in `legacy/`: each piece of work became a declared `Step` with its own record, and none of it did anything a function call did not.

### What an operation reads like

This is the audit, as it stands ([`ops/audit/run.py`](ops/audit/run.py)):

```python
def run(this: execution.Execution) -> execution.Succeeded:
    reply = ask_the_model(this)
    findings = get_findings(reply, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return execution.Succeeded(message=commit_message(findings))
```

`run` is a composed method: a short list of steps, all at one level of abstraction, each named for what it does, and it shows only the steps of a run that goes well: the steps are like commands in a pipe, and the first one that meets a fault raises `execution.Fault(reason)` and the run stops there (`ask_the_model` does, when the model gave no reply). A step that only calls one function of a module below under another name is not written: the function below takes the step's name and `run` calls it (`get_findings`, `commit_message`). The steps that do something of their own follow `run` in the same file, in the order `run` calls them, each one to four lines: `ask.py` puts the question to the model with its prompt, `findings.py` is what a finding is and how a reply is judged, `report.py` is the data of AUDIT.md, the file it goes to, the name of its template and the commit message. The text of AUDIT.md is the template `ops/audit/report.md.j2`, which ships with the audit and is read from its own files: a report is a template and data, and the view places values and loops without computing any. The operation is given the repository's files, its own files, the commit they are at and when the run began; it asks a model for findings in a set form, writes the report with `files.write`, and returns `execution.Succeeded` with the commit message that says what it found, or raises `execution.Fault` with the reason. It imports nothing that does input or output, reads no clock and calls no `open`. Only a module that says `Effects:` calls an effectful function of `core` (`llm.generate`, `files.write`): `run.py`, the steps, and `ask.py`; every other module is pure. [`tests/test_layers.py`](tests/test_layers.py) judges every module of an operation on `core` by what it imports and calls, so the same operation runs unchanged on a sandbox ([`tests/integration/sandbox.py`](tests/integration/sandbox.py)): the real `core`, real git and files in a temporary folder, only the `claude` command scripted. The operation does not call git and does not write the message out; `core` remembers the files the operation wrote, renders and checks the message, and commits.

### What `core` gives

An operation is given an `Execution`: the request, the `files` (the repository's tracked files as a read-only mapping from path to text), its `own_files` (the tracked text files of its own folder, `ops/<name>/`, except `runs/` and `requests/`, as a read-only mapping from a path relative to that folder to text: the files that ship with the operation, which it need not know the place of), the `head` (the commit they are at) and `started` (when the run began, with its time zone, New York), all read once when the run began. It changes a file only through `files.write(path, text)`, the path written from the repository's root, and it returns a `Succeeded` (the commit `message` as a `Commit` value) and it stops a run that cannot go on by raising a `Fault` (a `reason`). A write works only while the run is running, refuses a path outside the repository or under `.git`, `runs/` or `requests/` (records and requests are `core`'s own), notes in the record what was written, and is put back as it was if the run fails. `core` has 25 public names, and this section is the one place that lists them: each name once, with who needs it and why. A test ([`tests/test_layers.py`](tests/test_layers.py)) compares the three lists with the `__all__` of every public module and with the count in this sentence: a name exported and not listed, a name listed and not exported, or a name with no user or no reason fails it.

A new name answers three questions in writing, in the change that adds it:

1. What can the caller not do today, in the caller's own words?
2. Is the caller asking for one step of a sequence that `core` should own?
3. What is removed or merged in the same change? State the number of public names before and after.

The last change, on 21 December 2026: `execution.Fault` replaces `execution.Failed`. (1) a step of an operation could not stop the run on a fault of the outside world without every caller above it checking a returned value; (2) no; (3) `execution.Failed` is removed: 25 public names before, 25 after. The last name added, `template.render`, on 21 December 2026: (1) an operation could not turn data into text except by writing the layout in its own code, which is how the audit's report came to hold its whole text in Python; (2) no, it is one pure call; (3) nothing else is removed, and the audit's report text leaves Python for a template file: 24 public names before, 25 after. The names before it, on 20 December 2026, answered them so. `files.write`: (1) an operation could not change a file of the repository without handing core a whole mapping at the end, so the files could not be put back when the run failed; (2) no, it is one step an operation chooses, while core owns the commit that follows; (3) `execution.Change` is removed, which carried the files, and `execution.Succeeded` takes its place with the message alone: 23 public names before, 24 after. `execution.Succeeded`: (1) an operation could not say that its run went well and what it found without carrying files; (2) no; (3) it replaces `execution.Change`, counted above.

Everything else in `core` is a module named with an underscore (`core/_execution.py`, `core/_llm.py`, ...) that no code outside `core` and `tests` imports.

**For an operation** (`from core import llm`, then `llm.generate(...)`; `from core import files`, then `files.write(...)`):

| Name | Who needs it | Why |
|---|---|---|
| `llm.generate` | audit | ask a model for a reply in a set form, with a check, and get the reply or the reason; `may_read_files` lets it read the repository |
| `llm.describe` | audit | put the form of the reply, with an example, in the prompt |
| `llm.Failed` | audit | tell a refusal from an answer |
| `execution.Execution` | audit, the kernel | what the run gives: the request (the whole text of its file), the files as a mapping from path to text, its own files as a mapping from a path relative to its folder to text (a field, not a name), the head, and when it started |
| `execution.Succeeded` | audit, the kernel | what an operation returns when its run went well: the commit message that says what it found; the files it changed it wrote through `files.write` |
| `execution.Fault` | audit | what an operation raises when the outside world fails it (a model call timed out, no usable reply): the reason, which the record keeps and the run prints with no traceback; the files it wrote are put back. It replaces `execution.Failed`, which an operation returned |
| `template.render` | audit | a template's text and a data value in, text out (Jinja2 behind it, through `base`): a name the data lacks is an error, nothing is escaped, the layout reads as the text it makes; the caller gives the template text, and nothing is read from disk |
| `files.write` | audit | put text into a file of the repository, the path from its root, while the run is running; core refuses a path outside the repository or under `.git`, `runs/` or `requests/`, notes the write in the record, remembers the path and commits it with the run |
| `commit.Commit` | audit, eng, the kernel | the typed commit message: in `Succeeded.message`, and what the hook and the push guard read |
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
| `start.Environment` | the kernel | what a kernel establishes before it wakes the machine: the repository, the remote, the folder of the operations |
| `start.run_until_idle` | the kernel | the one call that wakes the machine and lets it answer every pending request in git; the kernel hands it a function from an operation's name to the operation, because `core` imports no operation |
| `start.Outcome` | the kernel | what it says of each request it answered, for the kernel to print |

**For the guards** (the commit-message hook and the push guard under `kernel/commit` and `kernel/push`):

| Name | Who needs it | Why |
|---|---|---|
| `guard.rejections_of_message` | the commit-message hook | every rule a message breaks: the nine that need only the message, then the kernel's own, which know the repository |
| `guard.Message` | the commit-message hook | the message read once, which the kernel's own rules are written over |
| `guard.Rejection` | the guards | one rejection: the rule that said no, and why |
| `guard.check` | the push guard | run rules of its own over a value and return every rejection |

`legacy` and `tools` take what they need from these modules and have no module of their own: a piece of `core` that only `legacy` wanted moved into `legacy`.

### How an operation is asked

A request is one tracked file, `ops/<name>/requests/<any-name>.md`, and its whole text is the request. It is pending while git tracks it. The commit that answers it also removes it: when the operation succeeds, that one commit holds the operation's files, the run's record and the removal; when it fails, the commit holds the record and the removal. So the log shows two commits, asked and answered; a crash loses nothing, because the file is still there; and when no request file is left, the machine is idle. To ask for an audit:

```
echo "Audit the documents against the code." > ops/audit/requests/now.md
git add ops/audit/requests && git commit -m "chore(audit): ask for an audit" && python3 tools/push.py
```

The workflow that wakes the machine runs on a push to main that touches `ops/*/requests/`, so the push starts the audit. A request for an operation that does not exist is answered by one commit that removes the file and says why; no folder is made for it.

### The life of the machine

A run ends in one of three ways. It returns a result (`execution.Succeeded`; a logical "no" as a result does not exist yet). It meets a fault of the outside world, such as a model call that timed out or gave no usable reply, which nobody in the operation can deal with: the operation raises `execution.Fault`. Or it has a bug, any other exception, recorded with its traceback and never retried. A fault is tried again by this machine, in the same run, up to three attempts in all (`MOST_ATTEMPTS_IN_A_RUN`): the files the attempt wrote are put back, the record notes the fault and the number of the attempt, and the operation is called again with the same things and no word of which attempt it is. A bug is not tried again, whatever the attempt. The audit's refused reply counts as a fault, because its step raises one.

The machine is a state machine in [`core/_execution.py`](core/_execution.py). Its states and moves are one table, and each effect happens on the move it belongs to, so neither the kernel above nor an operation below orders them. An effect that finds something out (a pull, a commit, a push) hands on the event that follows. A kernel only establishes the environment and wakes it; the machine pulls, finds the next request, runs it, commits, pushes and looks again, until no request is pending. A run makes one commit: the files the operation wrote, the run's record folder and the removal of its request together, or, when it failed, the record and the removal alone.

| From | Event | To | Effect of the move |
|---|---|---|---|
| `IDLE` | the kernel woke the machine | `SYNCING` | `git pull --rebase` when a remote was given; nothing without one |
| `SYNCING` | a request is pending | `RUNNING` | read the files and the head; make the run folder, write the started entry (it names the request's path); call the operation |
| `SYNCING` | nothing is pending | `IDLE` | the waking is over |
| `SYNCING` | the pull failed | `IDLE` | the waking ends; the outcome says why |
| `SYNCING` | the request names no operation | `DECLINING` | remove the request file and commit that alone, with the reason in the message |
| `DECLINING` | the removal was committed | `DECLINED` | push when a remote was given |
| `DECLINING` | the removal could not be committed | `IDLE` | put the request file back; the waking ends |
| `RUNNING` | the operation returned a success | `COMMITTING` | write the changed entry with the paths the run wrote (the record is now complete), remove the request file, stage those files, the removal and the record folder, make one commit with the operation's message |
| `RUNNING` | the operation raised `Fault` and attempts are left (fewer than three made) | `RUNNING` | put back every file the attempt wrote (a tracked file restored, a new file removed); write the faulted entry (the reason and the number of the attempt); call the operation again with the same files, head, request and start time |
| `RUNNING` | the operation raised `Fault` on its third attempt | `FAILED` | put back every file the attempt wrote; write the failed entry, whose reason says that three attempts were made and gives the last fault's reason (that is also what is shown), then commit the record alone with the removal of the request |
| `RUNNING` | the operation raised anything else (a bug), on any attempt | `FAILED` | as the row above, but the traceback is the record and `Type: message` is what is shown |
| `COMMITTING` | the commit was made | `COMMITTED` | push when a remote was given |
| `COMMITTING` | the commit was refused (git, or a hook, said no) | `FAILED` | unstage the files and the record, put the files the run wrote and the request file back as they were, then as the row above |
| `FAILED` | the record was committed | `RECORDED` | push when a remote was given |
| `FAILED` | the record could not be committed | `FAILED` | note that in the record, which stays on disk uncommitted; put the request file back; nothing is pushed |
| `FAILED` | the waking ends | `IDLE` | nothing: the request file is still there, and asking again would fail the same way |
| `COMMITTED`, `RECORDED`, `DECLINED` | there is no remote, so nothing was pushed | `SYNCING` | as the first row: look for the next request |
| `COMMITTED`, `RECORDED`, `DECLINED` | the push was accepted, first try or after one rebase | `PUSHED` | nothing |
| `COMMITTED`, `RECORDED`, `DECLINED` | the push was refused twice, or the rebase failed | `PUSH_REFUSED` | nothing: the commit is made and may not change |
| `PUSHED` | the run is over | `SYNCING` | as the first row: pull, and look for the next request |
| `PUSH_REFUSED` | the waking ends | `IDLE` | nothing: the push is not tried a third time |

`COMMITTED` means the files the run wrote, the record and the removal are in one commit; `RECORDED` means a failure is in a commit that holds the record and the removal alone; `DECLINED` means a commit holds the removal alone. The commit is made whether or not there is a remote: one request answered on a local repository is one tick of its state. Only the pull and the push need a remote.

A request that cannot be answered is not tried forever: every way a request stays in git (the commit refused, the record refused, the push refused, the pull failed) ends the waking, and every other way removes the file in a commit.

A pair of state and event that is not in the table raises. The record, and every file an operation writes, accept a write only in `RUNNING`; in any other state `note` and `files.write` raise. A committed record therefore cannot change, and core enforces that itself. Records stored before 20 December 2026 end in a `committed` or `published` entry, with the report in a commit of its own; records stored before the requests were files have no request path in their started entry; both are still read.

A kernel, after building the environment, is one call and a print (`kernel/launch.py`):

```python
lines = launch.wake(start.Environment(root=str(root), remote=REMOTE, operations=package))      # start.run_until_idle(env, load): one outcome for each request answered
sys.exit(launch.say(lines, summary))      # prints each line, appends it to the step summary when there is one, and exits non-zero if any request did not succeed
```

A machine given no remote pulls and pushes nothing.

## The three operations

| Operation | What it does | How you ask | What it leaves | Runs on |
|---|---|---|---|---|
| **audit** | Reads the documents and the code they describe, and lists what is wrong | Commit a file `ops/audit/requests/<any-name>.md` and push to main ([how](#how-an-operation-is-asked)) | `AUDIT.md`, replaced each time, and a record under `ops/audit/runs/`, in one commit | `core` |
| **trial** | Asks fresh copies of a model each question, scores the replies, writes the report | Append a line `<trial> [model]` to `trials/RUN` and push. On main the run is real. On a branch named `test/…` it is a test and stays there | A folder `trials/<trial>/runs/<time>/` with every call, the settings used and `RESULTS.md` | `legacy` |
| **eng** | Writes code from a request: a design, failing tests, then code. Not in use since 20 December, until its turn to be rewritten; its workflow still answers a push to a `request/…` branch | A commit of type `request` on a branch named `request/…` | Commits on the branch, then on main | `legacy` |

## The two kernels

A kernel establishes the environment and wakes the machine: where the repository is and which remote, if any. It knows no operation by name, finds no request and orders no workflow; `core` does that, in the machine above. The only thing it brings is `load`, a function from an operation's name to the operation in `ops/` (or none), because `core` imports nothing above it. Both kernels make the same call, `start.run_until_idle(env, load)` (through `kernel/launch.py`), get one outcome for each request answered, and print one line for each, or one saying that nothing was pending; a request that succeeded after a fault says how many attempts it took (`audit: succeeded after 2 attempts`).

The command-line kernel, `kernel/cli.py`, wakes the machine on the local repository: each request answered is one commit, which stays local. It names no remote unless asked with `--push REMOTE`.

The GitHub kernel, `kernel/github.py`, is GitHub Actions glue around that call. It builds the environment with the remote `origin`, makes the call, prints each line, appends it to the step summary when GitHub gives one, and exits non-zero if any request did not succeed. It reads nothing of GitHub's event: the request is a file in git, not a message. The workflow sets the bot's git identity in a step before it.

By hand: `python3 -m kernel.cli` (it pushes nothing unless given `--push origin`), `python3 -m ops.trial`, `python3 -m ops.eng`. `python3 -m kernel.cli list` names the operations the kernel can load.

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

A model is either a worker or the subject. When it is the subject of a trial, it receives the trial's text and question, and the answer is asked for in the form the arm names; an arm that names none is asked in JSON with a sample answer of 4, which the runner adds. A trial on 19 December showed why: asking for the answer through a form weakened the effect under study about fourfold ([answer-form](trials/answer-form/runs/2026-12-19-1947/RESULTS.md)).

## What guards main

- **The commit-message hook.** Every message has the form `type(scope): subject`, with the type from a fixed list. A message that does not fit is refused, with the reason and an example.
- **The pre-push hook.** A push to main runs both test suites. Red refuses the push and names the failing tests. It also refuses a commit that changes a stored record under any `runs/` folder, a trial's run folder that arrives in anything but a `run` commit, and a message that tells GitHub to skip its check.
- **The check on GitHub.** The same tests on GitHub's machine, on every push to main, plus a measure of coverage: every line and branch of `base`, `infra`, `core`, the audit and the kernel's own run files (`cli`, `github`, `launch`, `load`) must be reached by a test, or the check fails.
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
kernel/          load.py finds an operation, cli.py and github.py are the two kernels, launch.py what they share; commit/ and push/ judge commits and pushes; hooks/ holds git's two hooks
ops/audit/       run.py (`run`, the steps), ask.py (the question to the model), findings.py and report.py (the pure modules below it), instruction.md and report.md.j2 (files that ship with the audit, which it reads from its own files), requests/ (the pending requests, normally none), runs/
ops/trial/       the trial operation, on legacy
ops/eng/         the eng operation, on legacy, suspended
core/            public facades that only re-export: llm, execution, files, template, commit, trail, shape (for an operation), start (for a kernel), guard (for the guards); the working modules are `_`-named: _llm, _execution (it holds the state machine), _repo, _commit, _rules, _template, _trail
base/            shape.py (pydantic: `Shape`, `Text` and what a shape needs), template.py (jinja2: `render`); imports a library and nothing of ours
infra/           claude.py, git.py, fs.py
legacy/          the loop, the old model call, shapes and edits that the trial and eng still run on
tests/           the pytest suite: base/, infra/, core/, ops/, kernel/, integration/, test_layers.py, and captures/ (real outputs of the claude command)
tools/           test_tools.py (the older suite, for kernel's guards and for legacy) and push.py
trials/          one folder per trial: settings, plan, predictions, runs
```

## What is not done yet

- **The trial and eng are still on `legacy`.** Each is rewritten on `core` in its turn, the trial first. `pyproject.toml` lists them as the two exceptions in import-linter's `ignored_imports`, and the tool fails when a line no longer matches, so the list may only shrink.
- **Three files of the kernel still name an operation.** One reads `trial.yaml` to know which trials exist, and the commit and push rules speak of a trial's run folder. The layer test lists them.
- **Only the audit is asked as a file in git.** The trial is still asked by a line appended to `trials/RUN` and eng by a commit on a `request/…` branch, each with its own workflow; one rule for all three is in [BACKLOG.md](BACKLOG.md).
- **The audit's own judgment has known gaps.** It accepts a file listed as clean that does not exist, and a finding that contradicts its own quotation. Its report now says how many findings had their quotation found, and no longer calls them verified.
- **Two suites run side by side.** `tests/` covers the new layers fully. `tools/test_tools.py` covers the kernel's guards and `legacy`, and shrinks as `legacy` does.
- **The model's write-up of a trial is rejected often.** A rejected one still gets its report, with its title and figures by script.
- **The audit's record cannot be turned back into AUDIT.md by a script.** The old test of that was dropped with the old audit.
- **A commit that adds more than 40 lines states no reason yet.** CONVENTIONS says it should, and no hook asks for it.
- **Old records.** The records of two retired operations were removed on 20 December 2026 and remain at https://github.com/usurobor/placebo/tree/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/code and https://github.com/usurobor/placebo/tree/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/core/reproduce.
