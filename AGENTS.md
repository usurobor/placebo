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
7. The log of failures is the commit history. Each audit commits its report with one `Trail: <property>` line per verified finding, written by `ops/audit/step.py` from the model's JSON, which the loop (`ops/core/loop.py`) has read as a class. Only `ops/core/model.py` calls a model. There are three operations, each a package started by a request in the repository, run as `python3 -m ops.audit`, `python3 -m ops.trial <trial folder>` and `python3 -m ops.eng`; the steps of the trial operation (solve, judge, interpret) sit inside `ops/trial/`, those of eng (design, test, code) inside `ops/eng/`, and what is shared (the loop, edits) is in `ops/core/`. When the maintainer corrects you outside an audit, end the fix commit with the same line yourself. The word must be a property listed in TRAIL.md; the check fails otherwise. `git log --format='%(trailers:key=Trail,valueonly)' | sort | uniq -c` counts them.
8. Switch the hooks on before your first commit: `git config core.hooksPath hooks`. Never put `[skip ci]` or any other marker that stops GitHub's workflows in a commit message; the hook refuses such a push. The hook ([hooks/pre-push](hooks/pre-push)) runs the tests on a commit pushed to `main`; when they fail it runs the eng operation (`python3 -m ops.eng --fix`) on the failing test output, commits its fix and refuses that push. Push with `python3 tools/push.py` instead of `git push`: it pushes again after a fix, twice at most, and when the tests are still red it pushes the failing test and the attempts to a branch `failed/<ET date>-<test>` and leaves `main` untouched (exit code 2, the last line names the branch). A bare `git push` of a red `main` is refused. After a push to `main` that landed, the workflows run `python3 -m ops.eng --tidy`, which deletes a `failed/` branch once the failing test it was opened for is a test on `main`, and a `request/` branch once its tip is in `main`.
9. To ask for a fix, push a failing test. Operations never call each other; the push is the only way to ask. A script that raised in a workflow leaves `failure.md` in the run folder; the workflow gives it to `python3 -m ops.eng.test`, which writes the failing test, and pushes it. The code step of eng (`ops/eng/code`) may not edit `tools/test_tools.py` or any `fixtures/` folder.
    To ask for a change, push a branch `request/<name>` whose commit has type `request` and states the intent in its body; the workflow `eng` runs `python3 -m ops.eng` on it: design, then tests, then code, then lands on `main`.
10. When a rule in force gives the answer, make the call and say which rule decided it. Ask the maintainer only where you are in doubt, and then state the doubt in one line, so he can tell a real question from a habit. What a mechanism can do, a mechanism does: do not offer a model for it. Judged by the maintainer; no check holds this.

How Python is written here: [ops/eng/CONVENTIONS.md](ops/eng/CONVENTIONS.md).
