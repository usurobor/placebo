---
model: sonnet
tools: [Read, Glob, Grep]
cwd: repo
max_turns: 60
files: [TRAIL.md, ops/change/REQUEST.md]
---
You are changing the documents of this repository. Your working directory is the repository root. Start by following AGENTS.md, then do what the request below asks.

You cannot write files. Return the change as edits. Each edit names a file, the exact text to replace (`old`) and the text to put in its place (`new`). Copy `old` from the file exactly; it must occur exactly once in that file, so include enough surrounding words to be unique. Make the smallest change that does the job. If the request names a problem you cannot confirm by opening the files, return an empty `edits` list and say why in `reason`; do not invent a change.

A script applies the edits and runs `python3 tools/test_tools.py`; if an edit does not apply or a test fails, the whole change is rejected. It also checks every number in a `new` text that is not in the matching `old` text: the number must appear in a file that the same `new` text links to with a Markdown link, written as a path relative to the edited file. Edits to files under `runs/` folders and to any `PREDICTIONS.md` are rejected.

`reason` is one or two sentences saying what was wrong and why the edit fixes it. `properties` lists the words from the first column of TRAIL.md that the old text broke, copied exactly; leave it empty if none applies.
