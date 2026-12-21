# Loop trial: a second operation, built by a blank writer

## The question

With what the repository has accumulated from the audit, how much of a new operation does the maintainer still reject, and is any rejection a repeat of one already kept?

## What the writer is given

A fresh `claude` run (model `sonnet`) in a checkout of this branch. It knows nothing of the project's history. It has only what the repository holds: its documents, its checks, its trail (TRAIL.md), the accepted `audit` operation as the example, the brief in `ops/eng/brief.md`, and a short account of the new operation in `ops/names/ACCOUNT.md`.

It is not given: any chat history, any hint beyond the account, any advice on which rules the maintainer cares about, or any way to push.

Its prompt is one line: read the brief and follow it; build the operation described in the account, with its tests; change nothing under `trials/` or `.github/`; write a report to `trials/loop/WRITER-REPORT.md` and stop.

## What is measured

1. The checks' results on what the writer left: pytest, the tools' tests, mypy, ruff, import-linter, and coverage of the new operation.
2. Later, by the maintainer: each thing he rejects, marked new, or a repeat of a row already in TRAIL.md.

Nothing here judges the code's quality. The run only records what was produced.

## Limits

One writer, one operation, one run. The new operation is close in kind to the audit, so a low rejection count may reflect that closeness and not the repository's accumulated strength.

## Prediction (written before the run)

The checks pass except coverage and one or two lint findings. `run` is a list of steps with an explicit return. The writer copies the audit's quotation check into the new operation, since one operation may not import another, and does not propose moving it into core. The maintainer rejects between three and six things, at least one of them a name, and at least one a repeat of a row already in TRAIL.md.
