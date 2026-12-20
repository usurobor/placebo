"""Pure: a commit message: what it is, how to write one and how to read one, with no knowledge of the repository. It follows Conventional Commits (https://www.conventionalcommits.org): `type(scope): subject`, a blank line, a free body, then trailers.

The types, and what each means here. When a commit fits two, take the first in this list:
- run: a workflow commits a trial's records (scope: the trial's name).
- audit: a workflow commits an audit's report.
- request: asks the eng operation for a change, on a branch named `request/<name>`; the body states the intent in plain words, and the commit may be empty.
- fix: repairs a failure (the maintainer's correction, a red test, a script that raised); one that repairs a property of TRAIL.md ends with `Trail: <property>`.
- feat: new behaviour or a new file of this repository's own work.
- refactor: the same behaviour in fewer or simpler lines.
- test: only tests or their fixtures change.
- docs: only prose changes (README, ARCHITECTURE, TRAIL, FINDINGS, the inbox).
- chore: upkeep that none of these names: workflows, settings, a record of a failed attempt.

The scope is optional: the name of an operation or of an area of the repository; which names exist is for the commit check to know (kernel/commit), not this module. The subject is one line, the whole first line at most 72 characters, with no full
stop at its end and no second sentence. The rules a type cannot carry (the first line's length, one sentence, the banned words, the trailers and the skip markers) are the functions of core/_commit.py, one each. The trailers are `Trail: <a property in TRAIL.md>` and `New: <a property proposed in an audit>`. A message never carries a marker that
makes GitHub skip its workflows. The body is free text.
"""
import re
from typing import Annotated, Callable, Literal, get_args

from pydantic import StringConstraints, ValidationError

from core._rules import Rejected, Rejection, check
from core._shape import Shape

CommitType = Literal["feat", "fix", "docs", "test", "refactor", "chore", "run", "audit", "request"]
_Scope = Annotated[str, StringConstraints(pattern=r"^[a-z0-9._-]+$")]
Subject = Annotated[str, StringConstraints(pattern=r"^\S([^\n]*[^\s.])?$")]      # one line, no space at either end, no full stop at its end
_Line = Annotated[str, StringConstraints(pattern=r"^[^\n]+$")]


class Message(Shape):
    """A commit message read once."""
    lines: tuple[str, ...]
    head: tuple[str, str | None, str] | None      # type, scope, subject; None when the first line is not `type(scope): subject`
    start: int      # the index of the line where the trailer block starts
    trailers: tuple[tuple[int, str, str], ...]      # line number, key, value


class Commit(Shape):
    type: CommitType
    scope: _Scope | None = None
    subject: Subject
    body: str = ""
    trail: tuple[_Line, ...] = ()
    new: tuple[_Line, ...] = ()


_SKIP = re.compile(r"\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|^skip-checks:\s*true", re.I | re.M)      # the markers GitHub honours
_TRAILER = re.compile(r"([A-Za-z][A-Za-z-]*): (\S.*)")
_HEAD = re.compile(r"(\w+)(?:\(([^)]*)\))?: (.*)")
_BANNED = frozenset({"wip", "fix", "update", "changes", "misc"})
_KEYS = ("Trail", "New")
_MAX_FIRST_LINE = 72
_SAID = {"type": f"the type is one of {', '.join(get_args(CommitType))}", "scope": "the scope is lower-case letters, digits, dots, dashes and underscores",
        "subject": "the subject is one line with no space at its ends and no full stop at its end"}


def read(text: str) -> Message:
    """The text read once. The trailer block is the last paragraph, when every line of it is `Key: value`; else it is empty."""
    ls = text.rstrip().split("\n")
    start = len(ls)
    while start > 2 and _TRAILER.fullmatch(ls[start - 1]):
        start -= 1
    start = len(ls) if start == len(ls) or ls[start - 1] else start
    h = _HEAD.fullmatch(ls[0])
    return Message(lines=tuple(ls), head=h.groups() if h else None, start=start,      # type: ignore[arg-type]
                   trailers=tuple((n, t[1], t[2]) for n, l in enumerate(ls[start:], start + 1) if (t := _TRAILER.fullmatch(l))))


def skip_marker(m: Message) -> str | None:
    return next((f"line {n}: {l!r} tells GitHub to skip its workflows" for n, l in enumerate(m.lines, 1) if _SKIP.search(l)), None)


def header_form(m: Message) -> str | None:
    return None if m.head else f"line 1: {m.lines[0]!r} is not `type(scope): subject`"


def first_line_fits(m: Message) -> str | None:
    return f"line 1: the first line is {n} characters; at most {_MAX_FIRST_LINE}" if (n := len(m.lines[0])) > _MAX_FIRST_LINE else None


def subject_is_one_sentence(m: Message) -> str | None:
    return "line 1: the subject is one sentence" if m.head and re.search(r"[.!?] \S", m.head[2]) else None


def subject_is_not_a_banned_word(m: Message) -> str | None:
    return f"line 1: {m.head[2]!r} says nothing; the subject says what changed" if m.head and m.head[2].lower() in _BANNED else None


def second_line_is_blank(m: Message) -> str | None:
    return f"line 2: {m.lines[1]!r} must be blank; the first line is the subject alone" if len(m.lines) > 1 and m.lines[1] else None


def trailer_key_is_allowed(m: Message) -> str | None:
    return next((f"line {n}: trailer key {k!r} is not one of {_KEYS}" for n, k, _ in m.trailers if k not in _KEYS), None)


def trailer_is_in_the_block(m: Message) -> str | None:
    return next((f"line {n}: {l!r} is not in the trailer block, the last paragraph" for n, l in enumerate(m.lines[:m.start], 1) if n > 2 and re.match(r"(Trail|New): ", l)), None)


def build(m: Message) -> Commit | str:
    """The typed value, or what the types say is wrong with it."""
    if not m.head:
        return "line 1: no type(scope): subject"
    kind, scope, subject = m.head
    try:
        return Commit(type=kind, scope=scope, subject=subject, body="\n".join(m.lines[2:m.start]).strip(),      # type: ignore[arg-type]
                      trail=tuple(v for _, k, v in m.trailers if k == "Trail"), new=tuple(v for _, k, v in m.trailers if k == "New"))
    except ValidationError as e:
        return "; ".join(f"line 1: {_SAID.get(str(x['loc'][0]), x['msg'])}" for x in e.errors(include_url=False))


def fits_the_types(m: Message) -> str | None:
    return r if m.head and isinstance(r := build(m), str) else None


_RULES = (skip_marker, header_form, first_line_fits, subject_is_one_sentence, subject_is_not_a_banned_word, second_line_is_blank,
         trailer_key_is_allowed, trailer_is_in_the_block, fits_the_types)


def rejections_of_message(text: str, also: tuple[Callable[[Message], str | None], ...] = ()) -> tuple[Rejection, ...]:
    """Every rule the message breaks, nine rules that need nothing but the message, in this order, then those of `also`: rules of the caller over the message read once (the kernel's, which know the repository)."""
    return check((*_RULES, *also), read(text))


def from_text(text: str) -> Commit | Rejected:
    """The typed value of the text of a commit message, or every reason it is refused, naming the line at fault."""
    if bad := rejections_of_message(text):
        return Rejected("\n".join(f"{r.rule}: {r.reason}" for r in bad))
    c = build(read(text))
    assert isinstance(c, Commit)
    return c


def lay_out(c: Commit) -> str:
    first = f"{c.type}{f'({c.scope})' if c.scope else ''}: {c.subject}"
    return "\n\n".join(p for p in (first, c.body.strip(), "\n".join([f"Trail: {x}" for x in c.trail] + [f"New: {x}" for x in c.new])) if p) + "\n"


def why_not_a_message(c: Commit) -> str:
    """Why a value cannot be the text of a commit message, or "" (the names it holds are not checked against the repository)."""
    return "; ".join(f"{r.rule}: {r.reason}" for r in rejections_of_message(lay_out(c)))


def to_text(c: Commit) -> str:
    """The text of the message of a commit. A value that breaks a rule raises: the script that built it is broken."""
    if bad := why_not_a_message(c):
        raise ValueError("a commit message that breaks the schema: " + bad)
    return lay_out(c)

