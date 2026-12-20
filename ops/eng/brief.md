# The brief for a change to the code

What is handed, with the task, to whoever changes this repository's code: today a model directed by hand, later the eng operation. It holds only what is particular to handing over a change. The rules are in the documents it names, where tests hold them.

## Before you start

- Read [ARCHITECTURE.md](../../ARCHITECTURE.md) and [CONVENTIONS.md](../../CONVENTIONS.md). They say how this system is built and how code is written here.
- The hooks under `kernel/hooks/` judge every commit and push. A refusal is information: fix what it names. If you cannot fix it inside the rule, stop and report.
- A file under a `runs/` folder is a record and is never edited. A file under `ops/<name>/requests/` asks for a real run; add one only when the task says so.

## The task

One coherent change, stated by the task that comes with this brief: what should hold afterwards, and what must stay the same (the prompt a model receives, the text of a report, what a run does from outside).

## Before you commit

- Run every check to its end, then commit: `python3 -m pytest tests -q`, `python3 tools/test_tools.py`, `python3 -m mypy`. A check and a commit are never joined in one command.
- Do the second reading in [CONVENTIONS.md](../../CONVENTIONS.md), in writing.
- Push with `python3 tools/push.py`, and wait for GitHub's `check` on the commit. Line and branch coverage is measured there.

## What to report

- The commit, the result of GitHub's check, and the count of tests before and after.
- The files that carry the change, pasted where they are short.
- The second reading: your answer to each question for each file, with the line quoted, and beside each change you made because of it, the question that surfaced it.
- Anything you did differently from the task, and why. Anything you noticed that fits no question.
