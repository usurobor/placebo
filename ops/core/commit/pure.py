"""Pure: a commit message as text and as a `Commit`: render it, parse it, check a log of them."""
import re
from typing import get_args

from pydantic import ValidationError

from ops.core.commit.shapes import SKIP, TRAILER, Commit, CommitType, Known
from ops.core.step import Rejected

KEYS = ("Trail", "New")


def render(c: Commit) -> str:
    first = f"{c.type}{f'({c.scope})' if c.scope else ''}: {c.subject}"
    trailers = [f"Trail: {x}" for x in c.trail] + [f"New: {x}" for x in c.new]
    return "\n\n".join(p for p in (first, c.body.strip(), "\n".join(trailers)) if p) + "\n"


def example() -> str:
    return render(Commit(type="fix", scope="hooks", subject="refuse a push whose commits do not parse", body="The hook ran after the push was fixed.", trail=("checked",)))


def parse(text: str, known: Known) -> Commit | Rejected:
    """The typed value, or the reason naming the line at fault."""
    lines = text.rstrip().split("\n")
    for n, line in enumerate(lines, 1):
        if SKIP.search(line):
            return Rejected(f"line {n}: {line!r} tells GitHub to skip its workflows")
    if not (m := re.fullmatch(r"(\w+)(?:\(([^)]*)\))?: (.*)", lines[0])):
        return Rejected(f"line 1: {lines[0]!r} is not `type(scope): subject`")
    kind, scope, subject = m.groups()
    if len(lines) > 1 and lines[1]:
        return Rejected(f"line 2: {lines[1]!r} must be blank; the first line is the subject alone")
    allowed = known.trials if kind == "run" else known.scopes
    if scope is not None and scope not in allowed:
        return Rejected(f"line 1: scope {scope!r} is not one of {sorted(allowed)}")
    start = len(lines)
    while start > 2 and TRAILER.fullmatch(lines[start - 1]):
        start -= 1
    if start == len(lines) or lines[start - 1]:
        start = len(lines)
    trail: list[str] = []
    new: list[str] = []
    for n, line in enumerate(lines[start:], start + 1):
        key, value = line.split(": ", 1)
        if key not in KEYS:
            return Rejected(f"line {n}: trailer key {key!r} is not one of {KEYS}")
        if key == "Trail" and value not in known.properties:
            return Rejected(f"line {n}: {value!r} is not a property in TRAIL.md")
        (trail if key == "Trail" else new).append(value)
    for n, line in enumerate(lines[2:start], 3):
        if re.match(r"(Trail|New): ", line):
            return Rejected(f"line {n}: {line!r} is not in the trailer block, the last paragraph")
    try:
        return Commit(type=kind, scope=scope, subject=subject, body="\n".join(lines[2:start]).strip(), trail=tuple(trail), new=tuple(new))  # type: ignore[arg-type]
    except ValidationError as e:
        return Rejected("; ".join(f"{'the body' if x['loc'] == ('body',) else 'line 1'}: {x['msg'].removeprefix('Value error, ')}"
                                  + (f" (types: {', '.join(get_args(CommitType))})" if x["loc"] == ("type",) else "") for x in e.errors(include_url=False)))


def unparsed(log: str, known: Known) -> tuple[str, ...]:
    """From `git log --format=%h%x00%B%x01`: one line per commit that does not parse."""
    out = []
    for record in log.split("\x01"):
        sha, _, message = record.strip().partition("\x00")
        if sha and isinstance(r := parse(message, known), Rejected):
            out.append(f"{sha}: {r.reason}")
    return tuple(out)
