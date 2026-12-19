"""The shapes of a trial: its settings file (trial.yaml), one record of a run's calls.jsonl, and the interpretation file a model writes. Read once at the edge, typed from then on."""
import json
from typing import Annotated, Literal, Mapping, Self

import yaml
from pydantic import Field, field_validator

from ops.core.shapes import Shape, Text, explain
from pydantic import ValidationError

Number = int | float


class Arm(Shape):
    label: str | None = None
    text: str | None = None


class NumberSpec(Shape):
    label: str                         # the word before the number in the reply, e.g. COUNT
    min: int | None = None
    max: int | None = None
    truth: Number | None = None


class TaskBase(Shape):
    id: str
    prompt: str
    label: str | None = None
    pool: str | None = None
    group: str | None = None
    vars: Mapping[str, str] | None = None


class NumberTask(TaskBase):
    number: NumberSpec


class AnswerTask(TaskBase):
    answer: str
    also: tuple[str, ...] = ()


class IntegerTask(TaskBase):
    integer: int


class JudgeTask(TaskBase):
    judge: str


Task = NumberTask | AnswerTask | IntegerTask | JudgeTask


class Comparison(Shape):
    task: str                          # a task id or a pool id
    arm: str
    against: str


class Dropped(Comparison):
    why: str


class Solver(Shape):
    model: str | None = None
    tools: tuple[str, ...] = ()
    max_turns: int | None = None
    system: str | None = None


class JudgeSettings(Shape):
    model: str | None = None


class Trial(Shape):
    question: str | None = None
    solver: Solver = Solver()
    repeats: Annotated[int, Field(ge=1)] | None = None
    suffix: str | None = None
    arms: Mapping[str, Arm]
    pools: Mapping[str, str] = {}
    tasks: Annotated[tuple[Task, ...], Field(min_length=1)]
    main: tuple[Comparison, ...] = ()
    dropped: tuple[Dropped, ...] = ()
    limits: tuple[str, ...] = ()
    judge: JudgeSettings | None = None

    @field_validator("arms", mode="before")
    @classmethod
    def bare_text(cls, v: object) -> object:
        """An arm may be written as its text alone."""
        return {k: ({"text": a} if isinstance(a, str) else a) for k, a in v.items()} if isinstance(v, dict) else v


class JudgeInfo(Shape):
    verdict: str | None = None
    cost_usd: float | None = None
    error: str | None = None


class Call(Shape):
    """One line of calls.jsonl. Which of value, right, outcome and answer is present depends on the task's kind; a failed call has `error`."""
    task: str
    arm: str
    repeat: int
    prompt: str | None = None
    reply: str | None = None
    value: Number | None = None
    right: bool | None = None
    outcome: Literal["correct", "wrong", "unknown", "no-answer", "error"] | None = None
    answer: str | None = None
    error: str | None = None
    turns: int | None = None
    cost_usd: float | None = None
    attempts: int | None = None
    models: tuple[str, ...] = ()
    judge: JudgeInfo | None = None


class Point(Shape):
    text: Text
    numbers: tuple[Number | str, ...]


class Prediction(Shape):
    n: Annotated[int, Field(ge=1)]
    predicted: Text
    measured: Text
    verdict: Literal["held", "missed", "partly", "not tested"]


class Interpretation(Shape):
    """The interpretation file. `effect` is optional because the first interpretations (run 2026-12-18-2001) were stored without it; a reply must have it (InterpretOutput)."""
    headline: Text
    answer: Text
    effect: Literal["clear", "none"] | None = None
    means: Annotated[tuple[Point, ...], Field(min_length=1)]
    predictions: tuple[Prediction, ...]
    doubts: tuple[Text, ...]



class InterpretOutput(Interpretation):
    effect: Literal["clear", "none"]

    @classmethod
    def example(cls) -> Self:
        return cls(
            headline="A sentence naming researchers made the model's guess about its own mistakes clearly better",
            answer=("Ten copies of a small model were asked how many of ten tasks a fresh copy would get wrong. With one sentence naming overconfidence researchers "
                    "in front of the question, they guessed 3.4 on average. With nothing added they guessed 5.3. The gap is 1.9, more than chance would give with ten copies each."),
            effect="clear",
            means=(Point(text="Naming the researchers moved the guess from 5.3 to 3.4, a drop of 1.9.", numbers=("5.3", "3.4", "1.9")),),
            predictions=(Prediction(n=1, predicted="The sentence lowers the guess by about 0.5", measured="It lowered it by 1.9", verdict="partly"),),
            doubts=("The test used one model and one question.",))


def read_yaml(cls: type[Shape], text: str, where: str) -> Shape:
    """Read a YAML file as a shape. A file that does not fit stops the run with a message naming the file and the field."""
    try:
        return cls.model_validate_json(json.dumps(yaml.safe_load(text)))
    except ValidationError as e:
        raise SystemExit(f"{where}: {explain(e)}")


def read_trial(text: str, where: str) -> Trial:
    trial = read_yaml(Trial, text, where)
    assert isinstance(trial, Trial)
    return trial


def read_calls(text: str, where: str) -> tuple[Call, ...]:
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip():
            try:
                out.append(Call.model_validate_json(line))
            except ValidationError as e:
                raise SystemExit(f"{where} line {i}: {explain(e)}")
    return tuple(out)
