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
8. A step that fails for good (a script raised, or both replies rejected for the same reason) triggers the change operation once through `tools/trigger.py`. The change adds a test that fails for the failure, proves it fails, and only then fixes it; it may edit only `tools/` and `ops/`. A failure of the change itself triggers nothing.
