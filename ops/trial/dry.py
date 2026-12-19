"""Pure: the replies a dry run gives instead of a model's, shaped as each step expects."""
from typing import Literal, assert_never

from ops.trial.judge.step import JudgeOutput
from ops.trial.results import prediction_rows
from ops.trial.settings import AnswerTask, IntegerTask, InterpretOutput, JudgeTask, NumberTask, Point, Prediction, Task
from ops.trial.solve.step import SolveNumber, SolveText

DRY = [3, 5, 2, 6, 4, 1, 7, 0]          # the fixed list a dry run draws its counts from


def dry_interpret(predictions: str, effect: Literal["clear", "none"]) -> str:
    return InterpretOutput(headline="A dry-run headline.", answer="A dry-run answer.", effect=effect, means=(Point(text="A dry-run point.", numbers=()),),
                           predictions=tuple(Prediction(n=n, predicted="A dry-run prediction.", measured="A dry-run measurement.", verdict="partly") for n in prediction_rows(predictions)),
                           doubts=("A dry-run doubt.",)).model_dump_json()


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
