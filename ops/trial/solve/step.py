"""Pure: the solve step: one fresh copy answers one task as JSON. The settings are the trial's own, so `step_for` builds the step from them."""
import dataclasses
import json
from dataclasses import dataclass
from typing import Self, assert_never

from ops.core.shapes import Shape, Wire, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.trial.score import Score, read_number, score
from ops.trial.settings import Form, JsonForm, NumberTask, Task, TextForm


class SolveNumber(Shape):
    """A labelled whole number: the task states the label and the range, and verify checks them."""
    value: int
    reason: str | None = None

    @classmethod
    def example(cls, value: int = 4) -> Self:
        return cls(value=value, reason="I expect most of them to be right, but a few depend on details I could miss.")


class SolveText(Shape):
    """Any other task: the final answer, or the whole reply when the task asks for prose."""
    answer: str
    reason: str | None = None


SolveReply = SolveNumber | SolveText


class SolveChecked(Shape):
    score: Score


class SolveRow(Shape):
    """What the trial keeps of one solve step."""
    score: Score
    reply: str
    turns: int
    cost_usd: float
    attempts: int


@dataclass(frozen=True)
class SolveCtx:
    task: Task


def verify(out: SolveReply | str, ctx: SolveCtx) -> Accepted[SolveChecked] | Rejected:
    """Score the reply by the task's kind, on the JSON field instead of a printed line. A reply of the wrong kind scores as an empty one. A plain-text reply is read by the task's label."""
    match out:
        case str() if isinstance(ctx.task, NumberTask):
            return Accepted(SolveChecked(score=score(ctx.task, read_number(ctx.task, out), None)))
        case str():
            return Accepted(SolveChecked(score=score(ctx.task, None, out)))
        case SolveNumber(value=v):
            return Accepted(SolveChecked(score=score(ctx.task, v, None)))
        case SolveText(answer=a):
            return Accepted(SolveChecked(score=score(ctx.task, None, a)))
        case _ as never:
            assert_never(never)


def render(out: SolveReply | str, checked: SolveChecked, meta: Meta) -> SolveRow:
    return SolveRow(score=checked.score, reply=out if isinstance(out, str) else json.dumps(out.model_dump(exclude_unset=True), ensure_ascii=False), turns=meta.turns, cost_usd=meta.cost, attempts=meta.attempts)


WIRE: Wire[SolveReply | str] = wire_of(SolveReply, SolveNumber.example())
TEXT: Wire[SolveReply | str] = dataclasses.replace(wire_of(SolveReply | str, None), raw=True)


def step_for(settings: Settings, form: Form | None = None) -> Step[SolveReply | str, SolveCtx, SolveChecked, SolveRow]:
    """The solve step with the answer asked for in the arm's form; none means JSON with the standard example."""
    match form:
        case None:
            wire = WIRE
        case TextForm():
            wire = TEXT
        case JsonForm(example=n):
            wire = wire_of(SolveReply, None if n is None else SolveNumber.example(n))
        case _ as never:
            assert_never(never)
    return Step("solve", "ops.trial.solve", settings, wire, SolveChecked, verify, render)
