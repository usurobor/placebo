"""Shapes: the facts computed from a run, what the interpret step returns (a template over the facts), and the prose the report prints."""
from typing import Annotated, Literal, Self

from pydantic import Field

from ops.core.shapes import Shape, Text

PredictionVerdict = Literal["held", "missed", "not tested"]


class Average(Shape):
    id: str
    arm: str
    question: str
    version: str                       # the arm's label
    short: str                         # the arm's short name
    asked: str                         # the question's label
    mean: float


class Comparison(Shape):
    id: str
    arm: str
    against: str
    question: str
    version: str
    short: str
    baseline: str                      # the label of `against`
    baseline_short: str
    asked: str
    mean: float
    other: float                       # the mean of `against`
    d: float                           # mean minus other
    clear: bool                        # the rule: the range around d excludes 0
    copies: int


class Truth(Shape):
    id: str
    asked: str
    truth: float


class Counts(Shape):
    id: str
    calls: int
    failed: int
    no_number: int
    copies: int


class PredictionFact(Shape):
    id: str
    n: int
    text: str
    verdict: PredictionVerdict
    measured: str


Fact = Average | Comparison | Truth | Counts | PredictionFact


class InterpretOutput(Shape):
    """What the model returns, and what interpretation.json holds from 2026-12-19: text with `{m1}`-style placeholders that name facts. It writes no figure of its own and no title:
    the title is computed from the facts (`title` in facts.py)."""
    answer: Text
    effect: Literal["clear", "none"]
    means: Annotated[tuple[Text, ...], Field(min_length=1)]
    doubts: tuple[Text, ...]

    @classmethod
    def example(cls) -> Self:
        return cls(answer="Fresh copies of a small model were asked to forecast their own mistakes. The truth is {t1}. Naming researchers of overconfidence may help a model say less about its own mistakes.",
                   effect="clear", means=("The average guess was {m2}.", "{d1:full}."), doubts=("The test used one model and one question.",))


class PredictionRow(Shape):
    n: int
    predicted: str
    measured: str | None               # None: written as prose, no script judged it
    verdict: str | None


class Prose(Shape):
    """What the report prints of an interpretation."""
    headline: str
    answer: str
    means: tuple[str, ...]
    doubts: tuple[str, ...]
    predictions: tuple[PredictionRow, ...]
    computed: bool                     # the verdicts were computed from predictions.yaml
    figures: str | None = None         # a line of the averages, when the title is a headline that leaves them out
