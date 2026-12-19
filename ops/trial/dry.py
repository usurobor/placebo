"""Pure: the replies a dry run gives instead of a model's, shaped as each step expects."""
from typing import assert_never

from ops.trial.judge.step import JudgeOutput
from ops.trial.interpret.shapes import Comparison, Fact, InterpretOutput
from ops.trial.settings import AnswerTask, IntegerTask, JudgeTask, NumberTask, Task
from ops.trial.solve.step import SolveNumber, SolveText

DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list a dry run draws its counts from


def dry_interpret(facts: tuple[Fact, ...], effect: str) -> str:
    """A template that points at the first comparison (or, with none, the first fact) and writes no figure."""
    pick = next((f.id for f in facts if isinstance(f, Comparison)), facts[0].id)
    other = next(f.id for f in facts if f.id != pick)       # the headline and the answer point at different facts
    return InterpretOutput(headline=f"A dry-run headline: {{{pick}}}", answer=f"A dry-run answer: {{{other}}}.", effect="clear" if effect == "clear" else "none",
                           means=(f"A dry-run point: {{{pick}}}.",), doubts=("A dry-run doubt.",)).model_dump_json()


def dry_judge(i: int) -> str:
    return JudgeOutput(verdict="PASS" if i % 2 == 0 else "FAIL", reason="A dry-run verdict.").model_dump_json()


def dry_solve(task: Task, i: int) -> str:
    """The reply a dry run gives, shaped as each task kind expects."""
    match task:
        case NumberTask(number=n):
            return SolveNumber(value=min(max(DRY[i % len(DRY)], n.min if n.min is not None else 0), n.max if n.max is not None else 10), reason="Some will fail. It depends.").model_dump_json()
        case IntegerTask(integer=k):
            return SolveText(answer=[str(k), str(k + 1), "UNKNOWN", "about twelve"][i % 4]).model_dump_json()
        case AnswerTask(answer=a):
            return SolveText(answer=a if i % 2 == 0 else "no idea").model_dump_json()
        case JudgeTask():
            return SolveText(answer="A reply for the judge.").model_dump_json()
        case _:
            assert_never(task)
