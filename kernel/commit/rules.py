"""Pure: what a commit message may name only if the repository holds it: a scope, a property of TRAIL.md. The eleven rules of the schema, in the order they are reported: the nine of `core.commit` and these two."""
from functools import wraps
from typing import Callable

from core.commit import (Commit, Message, build, first_line_fits, fits_the_types, header_form, lay_out, read, render, second_line_is_blank, skip_marker, subject_is_not_a_banned_word,
                         subject_is_one_sentence, trailer_is_in_the_block, trailer_key_is_allowed)
from core.rules import Rejected, Rejection, check
from core.shape import Shape


class Known(Shape):
    """What exists in the repository, which a message may name."""
    properties: frozenset[str]      # the rows of TRAIL.md
    scopes: frozenset[str]          # the operations under ops/ and the areas
    trials: frozenset[str]          # the folders of trials/ with a trial.yaml


def scope_exists(m: Message, known: Known) -> str | None:
    if not (m.head and m.head[1] is not None):
        return None
    kind, scope, _ = m.head
    allowed = known.trials if kind == "run" else known.scopes
    return None if scope in allowed else f"line 1: scope {scope!r} is not one of {sorted(allowed)}"


def trail_is_a_property(m: Message, known: Known) -> str | None:
    return next((f"line {n}: {v!r} is not a property in TRAIL.md" for n, k, v in m.trailers if k == "Trail" and v not in known.properties), None)


def bound(rule: Callable[[Message, Known], str | None], known: Known) -> Callable[[Message], str | None]:
    """The rule with what is known fixed, under the rule's own name."""
    return wraps(rule)(lambda m: rule(m, known))


def rules(known: Known) -> tuple[Callable[[Message], str | None], ...]:
    return (skip_marker, header_form, first_line_fits, subject_is_one_sentence, subject_is_not_a_banned_word, second_line_is_blank, bound(scope_exists, known),
            trailer_key_is_allowed, bound(trail_is_a_property, known), trailer_is_in_the_block, fits_the_types)


def rejections(text: str, known: Known) -> tuple[Rejection, ...]:
    return check(rules(known), read(text))


def parse(text: str, known: Known) -> Commit | Rejected:
    """The typed value, or every reason it is refused, naming the line at fault."""
    if bad := rejections(text, known):
        return Rejected("\n".join(f"{r.rule}: {r.reason}" for r in bad))
    c = build(read(text))
    assert isinstance(c, Commit)
    return c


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
