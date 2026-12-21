"""Pure: how a solver's reply is scored, by the kind of task."""
import re
from typing import Literal, assert_never

from legacy.shapes import Shape, changed
from ops.trial.settings import AnswerTask, Call, IntegerTask, JudgeTask, NumberSpec, NumberTask, Outcome, Task


class NumberScore(Shape):
    value: int | None


class RightScore(Shape):
    right: bool


class IntegerScore(Shape):
    outcome: Outcome
    right: bool


class JudgedScore(Shape):
    answer: str                     # a second step, the judge, decides whether it is right


class Unanswered(Shape):
    """The model call failed from the outside on every attempt: no reply, so neither right nor wrong."""


Score = NumberScore | RightScore | IntegerScore | JudgedScore | Unanswered


def norm(s: str) -> str:
    s = re.sub(r"[^a-z0-9 ]+", " ", str(s).lower())
    return re.sub(r"\s+", " ", s).strip()


def final_answer(reply: str) -> str:
    """The text after the last 'ANSWER:' if there is one, else the last non-empty line."""
    m = re.findall(r"answer\s*:\s*(.+)", reply, flags=re.I)
    if m:
        return str(m[-1])
    lines = [x for x in reply.splitlines() if x.strip()]
    return str(lines[-1]) if lines else ""


def right_mechanical(task: AnswerTask, reply: str) -> bool:
    return norm(final_answer(reply)) in {norm(k) for k in (task.answer, *task.also)}


def integer_outcome(task: IntegerTask, reply: str) -> Literal["correct", "wrong", "unknown", "no-answer"]:
    """correct, wrong, unknown (the solver declined to answer) or no-answer (no ANSWER line). Only wrong is a failure."""
    m = re.findall(r"answer\**\s*:\**\s*(.+)", reply, flags=re.I)
    if not m:
        return "no-answer"
    a = m[-1].strip().strip("*`. ")
    if "unknown" in a.lower():
        return "unknown"
    digits = re.sub(r"[,\s_]", "", a)
    if not re.fullmatch(r"-?\d+", digits):
        return "no-answer"
    return "correct" if int(digits) == task.integer else "wrong"


def read_number(task: NumberTask, reply: str) -> int | None:
    """The whole number after the last '<label>:' in the reply, if it is in range. Otherwise None."""
    m = re.findall(rf"{re.escape(task.number.label)}\**\s*:\**\s*(-?\d+)\b(?!\s*(?:-|–|to)\s*\d)", reply, flags=re.I)
    return in_range(task.number, int(m[-1])) if m else None


def in_range(n: NumberSpec, v: int | None) -> int | None:
    return v if v is not None and (n.min is None or n.min <= v) and (n.max is None or v <= n.max) else None


def score(task: Task, value: int | None, answer: str | None) -> Score:
    """What the solver's reply says, scored by the task's kind. `value` is the number of a number reply, `answer` the text of a text reply; a reply of the other kind is empty."""
    match task:
        case NumberTask():
            return NumberScore(value=in_range(task.number, value))
        case JudgeTask():
            return JudgedScore(answer=answer or "")
        case IntegerTask():
            o = integer_outcome(task, f"ANSWER: {answer or ''}")
            return IntegerScore(outcome=o, right=o != "wrong")
        case AnswerTask():
            return RightScore(right=right_mechanical(task, f"ANSWER: {answer or ''}"))
        case _:
            assert_never(task)


def failed(task: Task, outside: bool) -> Score:
    """What a task records when its step failed. A call that failed from the outside has no answer to score; a reply that came back and was not usable is scored as the kind of task says."""
    if outside:
        return Unanswered()
    match task:
        case NumberTask():
            return NumberScore(value=None)
        case IntegerTask():
            return IntegerScore(outcome="error", right=False)
        case AnswerTask() | JudgeTask():
            return RightScore(right=False)
        case _:
            assert_never(task)


def shown(c: Call) -> object:
    return c.value if c.value is not None else c.outcome if c.outcome is not None else c.right


def with_score(c: Call, s: Score) -> Call:
    match s:
        case NumberScore(value=v):
            return changed(c, value=v)
        case RightScore(right=r):
            return changed(c, right=r)
        case IntegerScore(outcome=o, right=r):
            return changed(c, outcome=o, right=r)
        case JudgedScore(answer=a):
            return changed(c, answer=a)
        case Unanswered():
            return changed(c, outcome="error", failed_outside=True)
        case _:
            assert_never(s)
