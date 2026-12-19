"""Shapes: the facts computed from a run, what the interpret step returns (a template over the facts), the earlier stored forms, and the prose the report prints."""
from typing import Annotated, Literal, Self

from pydantic import Field

from ops.core.shapes import Shape, Text
from ops.trial.settings import Number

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


class LeftOut(Shape):
    id: str
    said: str


class PredictionFact(Shape):
    id: str
    n: int
    text: str
    verdict: PredictionVerdict
    measured: str


Fact = Average | Comparison | Truth | Counts | LeftOut | PredictionFact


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


class Headlined(InterpretOutput):
    """The stored form of runs up to 2026-12-19-0830, which had a model-written headline. Without `format`, placeholders print each fact in full; format 2 prints the short form, and `{id:full}` the full one.
    Read, never written."""
    headline: Text
    format: Literal[2] | None = None


class Point(Shape):
    """A point of the earlier format, with the figures its text states listed beside it."""
    text: Text
    numbers: tuple[Number | str, ...]


class Prediction(Shape):
    """A prediction of the earlier format, with the verdict the model gave."""
    n: Annotated[int, Field(ge=1)]
    predicted: Text
    measured: Text
    verdict: Literal["held", "missed", "partly", "not tested"]


class EarlierInterpretation(Shape):
    """The earlier format of interpretation.json (runs up to 2026-12-18-2148): figures and verdicts typed by the model. Read, never written. `effect` is optional because the first ones had none."""
    headline: Text
    answer: Text
    effect: Literal["clear", "none"] | None = None
    means: Annotated[tuple[Point, ...], Field(min_length=1)]
    predictions: tuple[Prediction, ...]
    doubts: tuple[Text, ...]


Stored = InterpretOutput | Headlined | EarlierInterpretation


class PredictionRow(Shape):
    n: int
    predicted: str
    measured: str | None               # None: written as prose, no script judged it
    verdict: str | None


class Prose(Shape):
    """What the report prints of an interpretation, from either format."""
    headline: str
    answer: str
    means: tuple[str, ...]
    doubts: tuple[str, ...]
    predictions: tuple[PredictionRow, ...]
    computed: bool                     # the verdicts were computed from predictions.yaml
    earlier: bool
    figures: str | None = None         # a line of the averages, when the title is a headline that leaves them out
