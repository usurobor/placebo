"""Pure: the judge step: one small model reads a task, a reply and a question, and says PASS or FAIL."""
from typing import Literal, Self, assert_never

from legacy.shapes import Shape, wire_of
from legacy.step import Accepted, Meta, Rejected, Settings, Step
from ops.trial.settings import CALL_ATTEMPTS


class JudgeOutput(Shape):
    verdict: Literal["PASS", "FAIL"]
    reason: str | None = None

    @classmethod
    def example(cls) -> Self:
        return cls(verdict="PASS", reason="The reply states the final answer the question asks for.")


class JudgeChecked(Shape):
    right: bool


class JudgeRow(Shape):
    right: bool
    verdict: Literal["PASS", "FAIL"]
    cost_usd: float


def verify(out: JudgeOutput, ctx: None) -> Accepted[JudgeChecked] | Rejected:
    """The task counts as right only on PASS. Anything else is wrong."""
    match out.verdict:
        case "PASS":
            return Accepted(JudgeChecked(right=True))
        case "FAIL":
            return Accepted(JudgeChecked(right=False))
        case _:
            assert_never(out.verdict)


def render(out: JudgeOutput, checked: JudgeChecked, meta: Meta) -> JudgeRow:
    return JudgeRow(right=checked.right, verdict=out.verdict, cost_usd=meta.cost)


def step_for(model: str) -> Step[JudgeOutput, None, JudgeChecked, JudgeRow]:
    return Step("judge", "ops.trial.judge", Settings(model=model, call_attempts=CALL_ATTEMPTS), wire_of(JudgeOutput, JudgeOutput.example(), JudgeOutput.model_json_schema), JudgeChecked, verify, render)
