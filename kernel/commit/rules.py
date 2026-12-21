"""Pure: what a commit message may name only if the repository holds it: a scope, a property of TRAIL.md. The eleven rules of the schema, in the order they are reported: the nine of `core.guard` and these two."""
from functools import wraps
from collections.abc import Callable

from core import commit
from core.commit import Rejected
from core.guard import Message, Rejection, rejections_of_message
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


# The order in which the rules of the schema are reported: the nine of `core.guard` and these two (`scope_exists`, `trail_is_a_property`) among them.
ORDER = ("skip_marker", "header_form", "first_line_fits", "subject_is_one_sentence", "subject_is_not_a_banned_word", "second_line_is_blank", "scope_exists",
         "trailer_key_is_allowed", "trail_is_a_property", "trailer_is_in_the_block", "fits_the_types")


def rejections(text: str, known: Known) -> tuple[Rejection, ...]:
    """Every rule the message breaks, in the order of `ORDER`: the nine that need only the message, from core, and the two that need the repository."""
    found = rejections_of_message(text, also=(bound(scope_exists, known), bound(trail_is_a_property, known)))
    return tuple(sorted(found, key=lambda r: ORDER.index(r.rule)))


def parse(text: str, known: Known) -> commit.Commit | Rejected:
    """The typed value, or every reason it is refused, naming the line at fault."""
    if bad := rejections(text, known):
        return Rejected("\n".join(f"{r.rule}: {r.reason}" for r in bad))
    c = commit.from_text(text)
    assert isinstance(c, commit.Commit)
    return c


def example() -> str:
    return commit.to_text(commit.Commit(type="fix", scope="hooks", subject="refuse a push whose commits do not parse", body="The hook ran after the push was fixed.", trail=("checked",)))


def unparsed(log: str, known: Known) -> tuple[str, ...]:
    """From `git log --format=%h%x00%B%x01`: one entry per commit that does not parse."""
    out = []
    for record in log.split("\x01"):
        sha, _, message = record.strip().partition("\x00")
        if sha and isinstance(r := parse(message, known), Rejected):
            out.append(f"{sha}: " + r.reason.replace("\n", "; "))
    return tuple(out)
