# For any agent working in this repository

Before your first change, read [TRAIL.md](TRAIL.md). It lists failures earlier agents made here, one word and one sentence each. In your first message, name the rows that bear on your task.

Then:

1. [README.md](README.md) says what this repository is. [CRITERIA.md](CRITERIA.md) says what may stay in it.
2. Never edit a file under a `runs/` folder or any `PREDICTIONS.md`; they are evidence. Held for `runs/` by the push rule `run_folders_are_not_edited` in [ops/core/push/pure.py](ops/core/push/pure.py); `PREDICTIONS.md` has no check.
   A test run is made on a branch named `test/<name>`, never on `main` ([trials/README.md](trials/README.md)).
3. Every number you write is copied from a file here and linked to it.
4. Run `python3 tools/test_tools.py` before you commit. It must pass.
5. Commit to `main` in small pieces, one change each. No pull requests.
   A message is `type(scope): subject` (the whole line at most 72 characters), a free body, then `Trail:` and `New:` trailers.
   The types, what each means and which to take are listed in the docstring of [ops/core/commit/shapes.py](ops/core/commit/shapes.py).
   Held by: [hooks/commit-msg](hooks/commit-msg) at commit time, [hooks/pre-push](hooks/pre-push) for every pushed commit, and `test_every_commit_after_the_marker_parses`.
6. When you make a failure of your own, or the maintainer corrects you, add a row to TRAIL.md in the same commit as the fix.
7. The log of failures is the commit history. Each audit commits its report with one `Trail: <property>` line per verified finding, written by `ops/audit/step.py` from the model's JSON, which the loop (`ops/core/loop.py`) has read as a class. Only `ops/core/model.py` calls a model. There are three operations, each a package started by a request in the repository, run as `python3 -m ops.audit`, `python3 -m ops.trial <trial folder>` and `python3 -m ops.code`; the steps of the trial operation (solve, judge, interpret) sit inside `ops/trial/`, and what is shared (the loop, edits, the reproduce step) is in `ops/core/`. When the maintainer corrects you outside an audit, end the fix commit with the same line yourself. The word must be a property listed in TRAIL.md; the check fails otherwise. `git log --format='%(trailers:key=Trail,valueonly)' | sort | uniq -c` counts them.
8. Switch the hooks on before your first commit: `git config core.hooksPath hooks`. Never put `[skip ci]` or any other marker that stops GitHub's workflows in a commit message; the hook refuses such a push. The hook ([hooks/pre-push](hooks/pre-push)) runs the tests on a commit pushed to `main`; when they fail it runs the code operation (`python3 -m ops.code --fix`) on the failing test output, commits its fix and refuses that push. Push with `python3 tools/push.py` instead of `git push`: it pushes again after a fix, twice at most, and when the tests are still red it pushes the failing test and the attempts to a branch `failed/<ET date>-<test>` and leaves `main` untouched (exit code 2, the last line names the branch). A bare `git push` of a red `main` is refused. After a push to `main` that landed, the workflows run `python3 -m ops.code --tidy`, which deletes a `failed/` branch once the failing test it was opened for is a test on `main`.
9. To ask for a fix, push a failing test. Operations never call each other; the push is the only way to ask. A script that raised in a workflow leaves `failure.md` in the run folder; the workflow gives it to `python3 -m ops.core.reproduce`, which writes the failing test, and pushes it. The code operation (`ops/code`) may not edit `tools/test_tools.py` or any `fixtures/` folder.
10. When a rule in force gives the answer, make the call and say which rule decided it. Ask the maintainer only where you are in doubt, and then state the doubt in one line, so he can tell a real question from a habit. What a mechanism can do, a mechanism does: do not offer a model for it. Judged by the maintainer; no check holds this.

## When you write Python here

The maintainer's rule, set on 19 Dec 2026: as close to functional programming and its type system as Python allows. Code written before that date does not follow all of it yet; new code does, and old code is moved over when it is touched.

- **Data is immutable.** A record is a frozen class. A function returns a new value and leaves its input alone.
- **A shape is a class.** Anything read from outside the program (a model's reply, a settings file, a stored record) is checked against a class when it enters, and typed from then on. Use pydantic models, frozen. No dictionaries with string keys passed between functions.
- **"One of these" is a type.** A fixed set of choices is a `Literal` or an `Enum`; "this or that" is a union of classes. Code that handles one handles every case with `match`, and ends with `assert_never` so the type checker finds a missing case.
- **Functions in the middle are pure.** A check takes data and returns a verdict. A renderer takes data and returns text. Neither reads a file, calls a model or touches git.
- **Effects stay at the edge.** Calling a model, reading and writing files, and pushing happen in one thin outer layer that calls the pure functions.
- **A rejection is a value.** A check returns "accepted" or "rejected, with the reason". An exception means the code is broken. The first goes back to the model; the second becomes a failing test.
- **Types are checked.** Every function has type hints, and `mypy --strict` (set in `pyproject.toml`) runs first in `python3 tools/test_tools.py`.
- **Related things are together.** A package holds everything that serves one thing, an operation or a step inside it. `ops/core` holds only what two or more operations use; code used by one operation or step lives in its package.
- **Inside a package, every module is one kind**, named by the first word of its docstring: `Shapes` (only class definitions of data), `Pure` (functions from values to values), `Effects` (the only modules that read or write files, call a model, run a process, or read the clock or the environment).
- A Shapes or Pure module imports no `subprocess`, `os`, `sys`, `pathlib`, `shutil`, `tempfile`, `datetime` or `time`, no Effects module, and calls no `open`, `print`, `.read_text` or `.write_text`; `random` only as `random.Random(seed)`.
- `test_every_module_is_one_kind` in `tools/test_tools.py` checks this for `ops/`, `tools/push.py` and `hooks/pre-push`. A module that mixes kinds is split, not excused.
- **Say it once (DRY).** Every fact, rule and shape has one home, and everything else is derived from it or points to it. For a shape, the class is the only statement. The schema text shown to a model, and the example with it, are generated from the class. No second schema in another language beside it.
- **Build only what is needed now (YAGNI).** Add a format, an export or an option when something in this repository needs it, and not before. A restructure ends with fewer lines than it started with, or says what forced more.
- **Take the simplest thing that works (KISS).** Fewer parts, fewer names, fewer files. When two designs do the job, the one a newcomer can read in a minute wins. A clever construct needs a reason written beside it.
- **Before you design something, name the standard way.** Say in one line how the language or the field usually does this (a package, a protocol, a hook, a library), and use it unless you can say why not. An agent's first design is whatever is quickest to write next to the code already there; the first design of the operations was folders of loose files loaded by path, written by an agent that could describe the standard way as soon as it was asked.
