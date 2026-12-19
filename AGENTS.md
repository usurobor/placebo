# For any agent working in this repository

Before your first change, read [TRAIL.md](TRAIL.md). It lists failures earlier agents made here, one word and one sentence each. In your first message, name the rows that bear on your task.

Then:

1. [README.md](README.md) says what this repository is. [CRITERIA.md](CRITERIA.md) says what may stay in it.
2. Never edit a file under a `runs/` folder or any `PREDICTIONS.md`. They are evidence.
3. Every number you write is copied from a file here and linked to it.
4. Run `python3 tools/test_tools.py` before you commit. It must pass.
5. Commit to `main` in small pieces, one change each, with a message that says what and why. No pull requests.
6. When you make a failure of your own, or the maintainer corrects you, add a row to TRAIL.md in the same commit as the fix.
7. The log of failures is the commit history. Each audit commits its report with one `Trail: <property>` line per verified finding, written by `ops/audit/render.py` from the model's JSON, which `tools/step.py` has checked against a schema. Only `tools/step.py` calls a model. When the maintainer corrects you outside an audit, end the fix commit with the same line yourself. The word must be a property listed in TRAIL.md; the check fails otherwise. `git log --format='%(trailers:key=Trail,valueonly)' | sort | uniq -c` counts them.
8. Switch the hook on before your first push: `git config core.hooksPath hooks`. The hook ([hooks/pre-push](hooks/pre-push)) runs the tests on a commit pushed to `main`; when they fail it runs the code operation (`ops/change`) on the failing test output, commits its fix and refuses that push. Push with `python3 tools/push.py` instead of `git push`: it pushes again after a fix, twice at most, and when the tests are still red it pushes the failing test and the attempts to a branch `failed/<ET date>-<test>` and leaves `main` untouched (exit code 2, the last line names the branch). A bare `git push` of a red `main` is refused.
9. To ask for a fix, push a failing test. Operations never call each other; the push is the only way to ask. A script that raised in a workflow leaves `failure.md` in the run folder; the workflow gives it to `ops/reproduce`, which writes the failing test, and pushes it. The code operation may not edit `tools/test_tools.py` or any `fixtures/` folder.
