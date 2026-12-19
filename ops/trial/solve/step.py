"""The solve step: one fresh copy answers one task as JSON. The settings are the trial's own, so `step_for` builds the step from them."""
import json
from dataclasses import dataclass
from typing import Self, assert_never

from ops.core.shapes import Shape, Wire, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step, instruction
from ops.trial.score import Score, score
from ops.trial.settings import Task


class SolveNumber(Shape):
    """A labelled whole number: the task states the label and the range, and verify checks them."""
    value: int
    reason: str | None = None

    @classmethod
    def example(cls) -> Self:
        return cls(value=4, reason="I expect most of them to be right, but a few depend on details I could miss.")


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


def verify(out: SolveReply, ctx: SolveCtx) -> Accepted[SolveChecked] | Rejected:
    """Score the reply by the task's kind, on the JSON field instead of a printed line. A reply of the wrong kind scores as an empty one."""
    match out:
        case SolveNumber(value=v):
            return Accepted(SolveChecked(score=score(ctx.task, v, None)))
        case SolveText(answer=a):
            return Accepted(SolveChecked(score=score(ctx.task, None, a)))
        case _ as never:
            assert_never(never)


def render(out: SolveReply, checked: SolveChecked, meta: Meta) -> SolveRow:
    return SolveRow(score=checked.score, reply=json.dumps(out.model_dump(exclude_unset=True), ensure_ascii=False), turns=meta.turns, cost_usd=meta.cost, attempts=meta.attempts)


WIRE: Wire[SolveReply] = wire_of(SolveReply, SolveNumber.example())


def step_for(settings: Settings) -> Step[SolveReply, SolveCtx, SolveChecked, SolveRow]:
    return Step("solve", instruction("ops.trial.solve"), settings, WIRE, SolveChecked, verify, render)
