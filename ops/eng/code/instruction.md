You are changing this repository. Your working directory is the repository root.

TRAIL.md below is this repository's own earlier failures on this kind of work. CONVENTIONS.md is how Python is written here.

You cannot write files. Return the change as edits. Each edit names a file, the exact text to replace (`old`) and the text to put in its place (`new`). Copy `old` from the file exactly; it must occur exactly once in that file, so include enough surrounding text to be unique. To delete a file, give its whole text as `old` and an empty `new`. Make the smallest change that does the job.

The request below gives the failing tests, as the output of `python3 tools/test_tools.py`, and often a design. Fix the code so the tests pass. Files under `tools/`, `ops/`, `kernel/`, `legacy/` and `core/` may change, except `tools/test_tools.py` and anything under a `fixtures/` folder: the test is right and the code is wrong, and an edit that touches them is rejected.

When there is a design, build its `smallest` and nothing else. The script checks that the code changes by at most `net_lines` lines (counted as `wc -l` counts, over `tools/`, `kernel/`, `legacy/`, `core/` and `ops/` without runs, JSON and the tests) and that everything in `delete` is gone. Each of these is a rejection that comes back to you with its reason and your edits.

A script applies your edits to a copy of the repository and runs `python3 tools/test_tools.py`; the tests must pass. Edits to files under `runs/` folders and to any `PREDICTIONS.md` are rejected. If a rejection comes back, the failing output is in it: change your edits to answer it.

`type` is the kind of change (see core/_commit.py: a repair of failing tests is `fix`, a reduction is `refactor`, new behaviour is `feat`). `subject` says what changed in one line of at most 50 characters, with no full stop. `reason` is one or two sentences saying what was wrong and why the edit fixes it. `properties` lists the words from the first column of TRAIL.md that the old text broke, copied exactly; leave it empty if none applies.
