"""Shapes: a push to main as the hook sees it: what it carries, what the tests said, and what to do about it."""
from ops.core.commit.shapes import Known
from ops.core.shapes import Shape


class Push(Shape):
    sha: str
    log: str            # `git log --format=%h%x00%B%x01` of the commits pushed
    known: Known


class Green(Shape):
    """The tests pass."""


class Red(Shape):
    """The tests fail, and what decides whether a fix may be tried."""
    output: str
    fails: tuple[str, ...]
    fixes_left: int
    has_model: bool
    head_is_pushed: bool
    tree_is_clean: bool


Tests = Green | Red


class Allow(Shape):
    """Let the push through."""


class Refuse(Shape):
    reasons: tuple[str, ...]


class Fix(Shape):
    """Ask the code operation to repair the code, commit its answer and refuse this push."""
    red: Red


Action = Allow | Refuse | Fix
