"""Pure: a commit message as text and as a `Commit`. Each rule is one function over a `Message`; RULES is the tuple `check` runs. What a type says (the set of types, the scope's characters,
a subject of one line with no full stop at its end, trailers of one line) is the class `Commit`; the rest is here."""
import re
from typing import get_args

from pydantic import ValidationError

from ops.core.commit.shapes import Commit, CommitType, Known, Message
from ops.core.rules import Rejection, check
from ops.core.step import Rejected

SKIP = re.compile(r"\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|^skip-checks:\s*true", re.I | re.M)      # the markers GitHub honours
TRAILER = re.compile(r"([A-Za-z][A-Za-z-]*): (\S.*)")
HEAD = re.compile(r"(\w+)(?:\(([^)]*)\))?: (.*)")
BANNED = frozenset({"wip", "fix", "update", "changes", "misc"})
KEYS = ("Trail", "New")
MAX_FIRST_LINE = 72
SAID = {"type": f"the type is one of {', '.join(get_args(CommitType))}", "scope": "the scope is lower-case letters, digits, dots, dashes and underscores",
        "subject": "the subject is one line with no space at its ends and no full stop at its end"}


def lines_of(m: Message) -> list[str]:
    return m.text.rstrip().split("\n")


def block(lines: list[str]) -> int:
    """Where the trailer block starts: the last paragraph, when every line of it is `Key: value`; else the end."""
    start = len(lines)
    while start > 2 and TRAILER.fullmatch(lines[start - 1]):
        start -= 1
    return len(lines) if start == len(lines) or lines[start - 1] else start


def subject_of(m: Message) -> str | None:
    h = HEAD.fullmatch(lines_of(m)[0])
    return h.group(3) if h else None


def trailers(lines: list[str]) -> list[tuple[int, str, str]]:
    return [(n, *line.split(": ", 1)) for n, line in enumerate(lines[block(lines):], block(lines) + 1)]    # type: ignore[misc]


def skip_marker(m: Message) -> str | None:
    return next((f"line {n}: {l!r} tells GitHub to skip its workflows" for n, l in enumerate(lines_of(m), 1) if SKIP.search(l)), None)


def header_form(m: Message) -> str | None:
    return None if HEAD.fullmatch(first := lines_of(m)[0]) else f"line 1: {first!r} is not `type(scope): subject`"


def first_line_fits(m: Message) -> str | None:
    n = len(lines_of(m)[0])
    return f"line 1: the first line is {n} characters; at most {MAX_FIRST_LINE}" if n > MAX_FIRST_LINE else None


def subject_is_one_sentence(m: Message) -> str | None:
    s = subject_of(m)
    return "line 1: the subject is one sentence" if s and re.search(r"[.!?] \S", s) else None


def subject_is_not_a_banned_word(m: Message) -> str | None:
    s = subject_of(m)
    return f"line 1: {s!r} says nothing; the subject says what changed" if s and s.lower() in BANNED else None


def second_line_is_blank(m: Message) -> str | None:
    ls = lines_of(m)
    return f"line 2: {ls[1]!r} must be blank; the first line is the subject alone" if len(ls) > 1 and ls[1] else None


def scope_exists(m: Message) -> str | None:
    h = HEAD.fullmatch(lines_of(m)[0])
    if not (m.known and h and h.group(2) is not None):
        return None
    allowed = m.known.trials if h.group(1) == "run" else m.known.scopes
    return None if h.group(2) in allowed else f"line 1: scope {h.group(2)!r} is not one of {sorted(allowed)}"


def trailer_key_is_allowed(m: Message) -> str | None:
    return next((f"line {n}: trailer key {k!r} is not one of {KEYS}" for n, k, _ in trailers(lines_of(m)) if k not in KEYS), None)


def trail_is_a_property(m: Message) -> str | None:
    known = m.known
    return next((f"line {n}: {v!r} is not a property in TRAIL.md" for n, k, v in trailers(lines_of(m)) if known and k == "Trail" and v not in known.properties), None)


def trailer_is_in_the_block(m: Message) -> str | None:
    ls = lines_of(m)
    return next((f"line {n}: {l!r} is not in the trailer block, the last paragraph" for n, l in enumerate(ls[:block(ls)], 1) if n > 2 and re.match(r"(Trail|New): ", l)), None)


def build(text: str) -> Commit | str:
    """The typed value, or what the types say is wrong with it."""
    ls = lines_of(Message(text=text))
    h = HEAD.fullmatch(ls[0])
    if not h:
        return "line 1: no type(scope): subject"
    ts = trailers(ls)
    try:
        return Commit(type=h.group(1), scope=h.group(2), subject=h.group(3), body="\n".join(ls[2:block(ls)]).strip(),      # type: ignore[arg-type]
                      trail=tuple(v for _, k, v in ts if k == "Trail"), new=tuple(v for _, k, v in ts if k == "New"))
    except ValidationError as e:
        return "; ".join(f"line 1: {SAID.get(str(x['loc'][0]), x['msg'])}" for x in e.errors(include_url=False))


def fits_the_types(m: Message) -> str | None:
    return r if HEAD.fullmatch(lines_of(m)[0]) and isinstance(r := build(m.text), str) else None


RULES = (skip_marker, header_form, first_line_fits, subject_is_one_sentence, subject_is_not_a_banned_word, second_line_is_blank, scope_exists,
         trailer_key_is_allowed, trail_is_a_property, trailer_is_in_the_block, fits_the_types)


def rejections(text: str, known: Known | None) -> tuple[Rejection, ...]:
    return check(RULES, Message(text=text, known=known))


def parse(text: str, known: Known | None) -> Commit | Rejected:
    """The typed value, or every reason it is refused, naming the line at fault."""
    if bad := rejections(text, known):
        return Rejected("\n".join(f"{r.rule}: {r.reason}" for r in bad))
    c = build(text)
    assert isinstance(c, Commit)
    return c


def lay_out(c: Commit) -> str:
    first = f"{c.type}{f'({c.scope})' if c.scope else ''}: {c.subject}"
    return "\n\n".join(p for p in (first, c.body.strip(), "\n".join([f"Trail: {x}" for x in c.trail] + [f"New: {x}" for x in c.new])) if p) + "\n"


def problems(c: Commit) -> str:
    """Why a value cannot be a commit message, or "" (the names it holds are not checked against the repository)."""
    return "; ".join(f"{r.rule}: {r.reason}" for r in rejections(lay_out(c), None))


def render(c: Commit) -> str:
    """The message of a commit. A value that breaks a rule raises: the script that built it is broken."""
    if bad := problems(c):
        raise ValueError("a commit message that breaks the schema: " + bad)
    return lay_out(c)


def example() -> str:
    return render(Commit(type="fix", scope="hooks", subject="refuse a push whose commits do not parse", body="The hook ran after the push was fixed.", trail=("checked",)))


def unparsed(log: str, known: Known) -> tuple[str, ...]:
    """From `git log --format=%h%x00%B%x01`: one entry per commit that does not parse."""
    out = []
    for record in log.split("\x01"):
        sha, _, message = record.strip().partition("\x00")
        if sha and isinstance(r := parse(message, known), Rejected):
            out.append(f"{sha}: " + r.reason.replace("\n", "; "))
    return tuple(out)
