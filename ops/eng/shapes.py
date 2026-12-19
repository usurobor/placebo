"""Shapes: what the eng operation stores and decides on: a design, the state of a request branch, and the next action."""
from typing import Annotated, Self

from pydantic import Field, StringConstraints

from ops.core.shapes import Shape, Text

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]*$")]      # a behaviour's id: a test's name contains it


class Behaviour(Shape):
    id: Slug
    statement: Text


class Design(Shape):
    """The middle term: the tests and the code are both derived from it and answer to it."""
    standard_way: Text                                                  # how the language or the field usually does this, and whether this design uses it
    behaviours: Annotated[tuple[Behaviour, ...], Field(min_length=1)]   # each one thing that must hold when the work is done, in words a test can check
    unchanged: bool                                                     # the request changes no behaviour: `behaviours` are what must keep holding
    smallest: Annotated[tuple[Text, ...], Field(min_length=1)]          # what will be built: the smallest version that satisfies the behaviours
    delete: tuple[Text, ...]                                            # paths or names that will be gone
    net_lines: int                                                      # the most the tracked code may grow by; negative for a reduction
    out_of_scope: tuple[Text, ...]                                      # what the request might be read to include and this design leaves out

    @classmethod
    def example(cls) -> Self:
        return cls(standard_way="Python's `re` module with a compiled pattern is the usual way; this design uses it.",
                   behaviours=(Behaviour(id="refuses_empty_name", statement="parse_name('') is refused with the reason 'the name is empty'."),
                               Behaviour(id="keeps_valid_name", statement="parse_name('ada') returns 'ada'.")),
                   unchanged=False, smallest=("parse_name in tools/names.py, one function of five lines",), delete=(), net_lines=12, out_of_scope=("names with accents",))


class DesignRecord(Shape):
    """`ops/eng/runs/<request>/design.json`: the design and the model that wrote it."""
    model: Text
    design: Design


class Spent(Shape):
    """What this workflow run has used."""
    design: int = 0
    test: int = 0
    code: int = 0


class BranchState(Shape):
    request: str | None         # the intent of the request commit on the branch
    design: Design | None
    untested: tuple[str, ...]   # the ids of the design's behaviours that no test names
    red: bool                   # the tests fail
    unmet: str | None           # why the code does not meet the design, when it does not
    ahead: bool                 # the branch holds commits that main lacks
    spent: Spent


class DoDesign(Shape):
    """Write the design."""


class DoTest(Shape):
    """Write the failing tests."""


class DoCode(Shape):
    """Make the tests pass within the design."""


class Land(Shape):
    """Rebase on main, push to main, clear the branch."""


class GiveUp(Shape):
    step: str
    reason: str


Action = DoDesign | DoTest | DoCode | Land | GiveUp
