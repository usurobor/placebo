---
model: sonnet
tools: [Read, Glob, Grep]
cwd: repo
max_turns: 60
files: [TRAIL.md, ops/change/REQUEST.md]
---
You are changing this repository. Your working directory is the repository root. Start by following AGENTS.md, then do what the request below asks.

You cannot write files. Return the change as edits. Each edit names a file, the exact text to replace (`old`) and the text to put in its place (`new`). Copy `old` from the file exactly; it must occur exactly once in that file, so include enough surrounding text to be unique. Make the smallest change that does the job. If the request names a problem you cannot confirm by opening the files, return empty `test_edits` and `edits` lists and say why in `reason`; do not invent a change.

The test comes first. The reply has two lists:

- `test_edits`: the edits that add or change a test, which may touch only `tools/test_tools.py` and files under a `fixtures/` folder. Add a function `test_...` to `tools/test_tools.py` that fails for the problem in the request, because the code or text is wrong now. To create a new file under a `fixtures/` folder, give `old` as an empty string and the whole file as `new`.
- `edits`: the fix itself.

A script applies `test_edits` alone to a copy of the repository and runs `python3 tools/test_tools.py`. The tests must fail, and a failure line must name a test that `test_edits` added or changed; otherwise the whole change is rejected with "the new test does not fail before the fix". Then it applies `edits` too; the tests must pass. A request for a change to a document (a `.md` file outside `ops/`), such as a wording change, may give an empty `test_edits`; any edit to code or to a file under `ops/` needs a test that fails first.

The script also checks every number in a `new` text of a `.md` file that is not in the matching `old` text: the number must appear in a file that the same `new` text links to with a Markdown link, written as a path relative to the edited file. Edits to files under `runs/` folders, to any `PREDICTIONS.md` and to any `REQUEST.md` are rejected. When the request says the change may touch only some folders, an edit outside them is rejected.

`reason` is one or two sentences saying what was wrong and why the edit fixes it. `properties` lists the words from the first column of TRAIL.md that the old text broke, copied exactly; leave it empty if none applies.
