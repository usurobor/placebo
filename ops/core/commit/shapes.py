"""Shapes: a commit message. It follows Conventional Commits (https://www.conventionalcommits.org): `type(scope): subject`, a blank line, a free body, then trailers.

The types, and what each means here. When a commit fits two, take the first in this list:
- run: a workflow commits a trial's records (scope: the trial's name).
- audit: a workflow commits an audit's report.
- request: asks the eng operation for a change, on a branch named `request/<name>`; the body states the intent in plain words, and the commit may be empty.
- fix: repairs a failure (the maintainer's correction, a red test, a script that raised); one that repairs a property of TRAIL.md ends with `Trail: <property>`.
- feat: new behaviour or a new file of this repository's own work.
- refactor: the same behaviour in fewer or simpler lines.
- test: only tests or their fixtures change.
- docs: only prose changes (README, AGENTS, TRAIL, FINDINGS, the inbox).
- chore: upkeep that none of these names: workflows, settings, a record of a failed attempt.

The scope is optional: an operation under ops/ (audit, trial, eng, core) or hooks, docs, inbox. The subject is one line, the whole first line at most 72 characters, with no full
stop at its end and no second sentence. The rules a type cannot carry (the first line's length, one sentence, the banned words, the trailers and the skip markers) are the functions of ops/core/commit/pure.py, one each. The trailers are `Trail: <a property in TRAIL.md>` and `New: <a property proposed in an audit>`. A message never carries a marker that
makes GitHub skip its workflows. The body is free text.
"""
from typing import Annotated, Literal

from pydantic import StringConstraints

from ops.core.shapes import Shape

CommitType = Literal["feat", "fix", "docs", "test", "refactor", "chore", "run", "audit", "request"]
Scope = Annotated[str, StringConstraints(pattern=r"^[a-z0-9._-]+$")]
Subject = Annotated[str, StringConstraints(pattern=r"^\S([^\n]*[^\s.])?$")]      # one line, no space at either end, no full stop at its end
Line = Annotated[str, StringConstraints(pattern=r"^[^\n]+$")]


class Known(Shape):
    """What exists in the repository, which a message may name."""
    properties: frozenset[str]      # the rows of TRAIL.md
    scopes: frozenset[str]          # the operations under ops/ and the areas
    trials: frozenset[str]          # the folders of trials/ with a trial.yaml


class Message(Shape):
    """A commit message read once, and what exists; `known` None: do not check names against the repository (a script that renders a message)."""
    lines: tuple[str, ...]
    head: tuple[str, str | None, str] | None      # type, scope, subject; None when the first line is not `type(scope): subject`
    start: int      # the index of the line where the trailer block starts
    trailers: tuple[tuple[int, str, str], ...]      # line number, key, value
    known: Known | None = None


class Commit(Shape):
    type: CommitType
    scope: Scope | None = None
    subject: Subject
    body: str = ""
    trail: tuple[Line, ...] = ()
    new: tuple[Line, ...] = ()
