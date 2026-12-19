"""Pure: the shapes of a trial: its settings file (trial.yaml), one record of a run's calls.jsonl, and the interpretation file a model writes. Read once at the edge, typed from then on."""
import json
from typing import Annotated, Literal, Self

import yaml
from pydantic import BeforeValidator, Field

from ops.core.shapes import Shape, Text, changed, explain
from pydantic import ValidationError

Number = int | float


def listed(key: str, value: str) -> BeforeValidator:
    """A mapping in a settings file becomes a list of records: the mapping's key goes in the field `key`, and a bare string is the field `value`."""
    def convert(v: object) -> object:
        if isinstance(v, dict):      # a dictionary: the file as parsed, at the edge
            return tuple({key: k, **(x if isinstance(x, dict) else {value: x})} for k, x in v.items())
        return tuple(v) if isinstance(v, list) else v      # a list: the form a run's copy of trial.yaml is written in
    return BeforeValidator(convert)


class Arm(Shape):
    id: str
    label: str | None = None
    text: str | None = None


class Pool(Shape):
    id: str
    label: str


class Var(Shape):
    name: str
    value: str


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
    vars: Annotated[tuple[Var, ...], listed("name", "value")] | None = None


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
    arms: Annotated[tuple[Arm, ...], listed("id", "text")]
    pools: Annotated[tuple[Pool, ...], listed("id", "label")] = ()
    tasks: Annotated[tuple[Task, ...], Field(min_length=1)]
    main: tuple[Comparison, ...] = ()
    dropped: tuple[Dropped, ...] = ()
    limits: tuple[str, ...] = ()
    judge: JudgeSettings | None = None

    def arm_ids(self) -> tuple[str, ...]:
        return tuple(a.id for a in self.arms)

    def label_of(self, arm: str) -> str:
        """An arm's label, or its id when it has none."""
        return next((a.label if a.label is not None else a.id for a in self.arms if a.id == arm), arm)

    def text_of(self, arm: str) -> str:
        return next((a.text or "" for a in self.arms if a.id == arm), "")

    def question_label(self, k: str) -> str:
        """The label of a pool or task id, or the id itself."""
        return next((p.label for p in self.pools if p.id == k), next((x.label or x.id for x in self.tasks if x.id == k), k))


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


def narrow(t: Trial, arms: list[str] | None, tasks: list[str] | None) -> tuple[Trial, tuple[Dropped, ...]]:
    """Keep the named arms and tasks. Returns the narrowed trial and the comparisons under `main` that this drops, each with the reason."""
    new_arms = tuple(a for a in t.arms if not arms or a.id in arms)
    new_tasks = tuple(x for x in t.tasks if x.id in tasks) if tasks else t.tasks
    pools = tuple(p for p in t.pools if any(x.pool == p.id for x in new_tasks))
    ran = {x.id for x in new_tasks} | {p.id for p in pools}
    kept, dropped = [], []
    for m in t.main:
        why = [f"task `{m.task}` was not run"] * (m.task not in ran) + [f"arm `{a}` was not run" for a in (m.arm, m.against) if a not in {x.id for x in new_arms}]
        (dropped.append(Dropped(task=m.task, arm=m.arm, against=m.against, why="; ".join(why))) if why else kept.append(m))
    return changed(t, arms=new_arms, tasks=new_tasks, pools=pools, main=tuple(kept)), tuple(dropped)
