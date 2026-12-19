"""Shapes: a commit message. It follows Conventional Commits (https://www.conventionalcommits.org): `type(scope): subject`, a blank line, a free body, then trailers.

The types, and what each means here. When a commit fits two, take the first in this list:
- run: a workflow commits a trial's records (scope: the trial's name).
- audit: a workflow commits an audit's report.
- fix: repairs a failure (the maintainer's correction, a red test, a script that raised); one that repairs a property of TRAIL.md ends with `Trail: <property>`.
- feat: new behaviour or a new file of this repository's own work.
- refactor: the same behaviour in fewer or simpler lines.
- test: only tests or their fixtures change.
- docs: only prose changes (README, AGENTS, TRAIL, FINDINGS, the inbox).
- chore: upkeep that none of these names: workflows, settings, a record of a failed attempt.

The scope is optional: an operation under ops/ (audit, trial, code, core) or hooks, docs, inbox. The subject is one line, the whole first line at most 72 characters, with no full
stop at its end and no second sentence. The trailers are `Trail: <a property in TRAIL.md>` and `New: <a property proposed in an audit>`. A message never carries a marker that
makes GitHub skip its workflows. The body is free text.
"""
import re
from typing import Annotated, Literal, Self

from pydantic import StringConstraints, field_validator, model_validator

from ops.core.shapes import Shape, Text

CommitType = Literal["feat", "fix", "docs", "test", "refactor", "chore", "run", "audit"]
SKIP = re.compile(r"\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|^skip-checks:\s*true", re.I | re.M)      # the markers GitHub honours
TRAILER = re.compile(r"([A-Za-z][A-Za-z-]*): (\S.*)")
BANNED = frozenset({"wip", "fix", "update", "changes", "misc"})
MAX_FIRST_LINE = 72


class Known(Shape):
    """What exists in the repository, which a message may name."""
    properties: frozenset[str]      # the rows of TRAIL.md
    scopes: frozenset[str]          # the operations under ops/ and the areas
    trials: frozenset[str]          # the folders of trials/ with a trial.yaml


class Commit(Shape):
    type: CommitType
    scope: Annotated[str, StringConstraints(pattern=r"[a-z0-9._-]+")] | None = None
    subject: Text
    body: str = ""
    trail: tuple[Text, ...] = ()
    new: tuple[Text, ...] = ()

    @field_validator("subject")
    @classmethod
    def _subject(cls, v: str) -> str:
        if "\n" in v or v != v.strip():
            raise ValueError("the subject is one line with no spaces at its ends")
        if v.endswith("."):
            raise ValueError("the subject has no full stop at its end")
        if re.search(r"[.!?] \S", v):
            raise ValueError("the subject is one sentence")
        if v.lower() in BANNED:
            raise ValueError(f"{v!r} says nothing; the subject says what changed")
        return v

    @field_validator("subject", "body")
    @classmethod
    def _no_skip(cls, v: str) -> str:
        if m := SKIP.search(v):
            raise ValueError(f"{m.group(0)!r} tells GitHub to skip its workflows")
        return v

    @model_validator(mode="after")
    def _first_line(self) -> Self:
        first = f"{self.type}{f'({self.scope})' if self.scope else ''}: {self.subject}"
        if len(first) > MAX_FIRST_LINE:
            raise ValueError(f"the first line is {len(first)} characters; at most {MAX_FIRST_LINE}")
        last = self.body.split("\n\n")[-1].splitlines()
        if not (self.trail or self.new) and last and all(TRAILER.fullmatch(x) for x in last):
            raise ValueError("the body ends in lines of the form `Key: value`, which would read as trailers")
        return self
