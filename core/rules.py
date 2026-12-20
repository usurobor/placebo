"""Pure: a rule is a small named function from a value to nothing (it holds) or the reason it does not. `check` runs a tuple of rules over a value and returns every rejection, not the first."""
from dataclasses import dataclass
from typing import Callable, TypeVar

from core.shape import Shape

__all__ = ["Rejected", "Rejection", "check"]
_T = TypeVar("_T")


class Rejection(Shape):
    rule: str
    reason: str


def check(rules: tuple[Callable[[_T], str | None], ...], value: _T) -> tuple[Rejection, ...]:
    return tuple(Rejection(rule=r.__name__, reason=why) for r in rules if (why := r(value)))


@dataclass(frozen=True)
class Rejected:
    reason: str
