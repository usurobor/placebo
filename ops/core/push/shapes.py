"""Shapes: a push to main as the hook sees it: what it carries, what the tests said, and what the push is told."""
from ops.core.commit.shapes import Known
from ops.core.shapes import Shape


class Touch(Shape):
    """One file a commit changed: git's status letter (A added, M modified, D deleted), the path, and the lines it added there (0 for a binary file)."""
    status: str
    path: str
    added: int = 0


class Pushed(Shape):
    """A commit of the push: its type and scope when its message parses (else None), and the files it changed."""
    sha: str
    type: str | None
    scope: str | None
    touches: tuple[Touch, ...]


class Push(Shape):
    sha: str
    log: str            # `git log --format=%h%x00%B%x01` of the commits pushed
    known: Known
    commits: tuple[Pushed, ...]


class Green(Shape):
    """The tests pass."""


class Red(Shape):
    """The tests fail: the FAIL lines of the run."""
    fails: tuple[str, ...]


Tests = Green | Red


class Allow(Shape):
    """Let the push through."""


class Refuse(Shape):
    reasons: tuple[str, ...]


Action = Allow | Refuse
