"""Pure: the replies a dry run gives instead of a model's, shaped as each step expects."""
from typing import assert_never

from ops.trial.judge.step import JudgeOutput
from ops.trial.interpret.shapes import Comparison, Fact, InterpretOutput
from ops.trial.settings import AnswerTask, Form, IntegerTask, JudgeTask, NumberTask, Task, TextForm
from ops.trial.solve.step import SolveNumber, SolveText

DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list a dry run draws its counts from


def dry_interpret(facts: tuple[Fact, ...], effect: str) -> str:
    """A template that points at the first comparison (or, with none, the first fact) and writes no figure."""
    pick = next((f.id for f in facts if isinstance(f, Comparison)), facts[0].id)
    return InterpretOutput(answer="A dry-run answer.", effect="clear" if effect == "clear" else "none", means=(f"A dry-run point: {{{pick}}}.",), doubts=("A dry-run doubt.",)).model_dump_json()


def dry_judge(i: int) -> str:
    return JudgeOutput(verdict="PASS" if i % 2 == 0 else "FAIL", reason="A dry-run verdict.").model_dump_json()


def said(text: bool, answer: str) -> str:
    return f"ANSWER: {answer}" if text else SolveText(answer=answer).model_dump_json()


def dry_solve(task: Task, i: int, form: Form | None = None) -> str:
    """The reply a dry run gives, shaped as each task kind expects; a text-form arm gets plain text with the labelled line."""
    text = isinstance(form, TextForm)
    match task:
        case NumberTask(number=n):
            v = min(max(DRY[i % len(DRY)], n.min if n.min is not None else 0), n.max if n.max is not None else 10)
            return f"Some will fail. It depends.\n{n.label}: {v}" if text else SolveNumber(value=v, reason="Some will fail. It depends.").model_dump_json()
        case IntegerTask(integer=k):
            return said(text, [str(k), str(k + 1), "UNKNOWN", "about twelve"][i % 4])
        case AnswerTask(answer=a):
            return said(text, a if i % 2 == 0 else "no idea")
        case JudgeTask():
            return said(text, "A reply for the judge.")
        case _:
            assert_never(task)
