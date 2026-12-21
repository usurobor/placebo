"""Pure: the shapes of a trial: its settings file (trial.yaml), its predictions file (predictions.yaml) and one record of a run's calls.jsonl. Read once at the edge, typed from then on."""
import json
from typing import Annotated, Literal, Self

import yaml
from pydantic import BeforeValidator, Field, model_validator

from legacy.shapes import Shape, Text, explain
from pydantic import ValidationError

Number = int | float
CALL_ATTEMPTS = 3      # a call to the model that fails from the outside is tried again until this many attempts have been made in all, for the solver and the judge alike
Outcome = Literal["correct", "unknown", "wrong", "no-answer", "error"]      # of one call of an integer task; the report's table of outcomes has a column for each, in this order


def listed(key: str, value: str) -> BeforeValidator:
    """A mapping in a settings file becomes a list of records: the mapping's key goes in the field `key`, and a bare string is the field `value`."""
    def convert(v: object) -> object:
        if isinstance(v, dict):      # a dictionary: the file as parsed, at the edge
            return tuple({key: k, **(x if isinstance(x, dict) else {value: x})} for k, x in v.items())
        return tuple(v) if isinstance(v, list) else v      # a list: the form a run's copy of trial.yaml is written in
    return BeforeValidator(convert)


class TextForm(Shape):
    kind: Literal["text"] = "text"      # the arm's text and the task as written; the reply is read by its labelled line


class JsonForm(Shape):
    kind: Literal["json"] = "json"
    example: int | None = None          # the number in the example reply; none shows no example


Form = Annotated[TextForm | JsonForm, Field(discriminator="kind")]


class Arm(Shape):
    id: str
    label: str | None = None
    short: str | None = None           # a short lower-case name for inside a sentence; the label when absent
    text: str | None = None
    form: Form | None = None           # how the answer is asked for; absent: JSON with the standard example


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


class Solver(Shape):
    model: str | None = None
    tools: tuple[str, ...] = ()
    max_turns: int | None = None
    system: str | None = None


class JudgeSettings(Shape):
    model: str | None = None


YesIs = Literal["closer_to_truth", "lower", "higher"]      # which way the first comparison under `main` must go for the answer to the question to be yes


class Answers(Shape):
    """The possible answers to the trial's question, each a headline sentence in everyday words, written before any run. `{pct}` is filled by code with a whole percent."""
    yes: str
    no: str
    unclear: str

    @model_validator(mode="after")
    def slots(self) -> Self:
        if self.yes.count("{pct}") > 1 or self.unclear.count("{pct}") > 1 or "{" in self.no or any("{" in x.replace("{pct}", "") for x in (self.yes, self.unclear)):
            raise ValueError("`yes` and `unclear` may hold the slot {pct} at most once, `no` none, and no other braces")
        return self


class Trial(Shape):
    question: str | None = None
    answers: Answers | None = None     # the question's possible answers, from which the report's title is chosen
    yes_is: YesIs | None = None
    solver: Solver = Solver()
    repeats: Annotated[int, Field(ge=1)] | None = None
    suffix: str | None = None
    arms: Annotated[tuple[Arm, ...], listed("id", "text")]
    pools: Annotated[tuple[Pool, ...], listed("id", "label")] = ()
    tasks: Annotated[tuple[Task, ...], Field(min_length=1)]
    main: tuple[Comparison, ...] = ()
    dropped: tuple[()] = ()      # a run is always whole; kept empty only so the stored trial.yaml of runs 2026-12-19-1150 and 2026-12-19-1201, which hold `dropped: []`, still read
    limits: tuple[str, ...] = ()
    judge: JudgeSettings | None = None

    @model_validator(mode="after")
    def answers_say_which_way(self) -> Self:
        if (self.answers is None) != (self.yes_is is None):
            raise ValueError("`answers` and `yes_is` go together")
        return self

    def arm_ids(self) -> tuple[str, ...]:
        return tuple(a.id for a in self.arms)

    def label_of(self, arm: str) -> str:
        """An arm's label, or its id when it has none."""
        return next((a.label if a.label is not None else a.id for a in self.arms if a.id == arm), arm)

    def short_of(self, arm: str) -> str:
        """An arm's short name, or its label when it has none."""
        return next((a.short for a in self.arms if a.id == arm and a.short is not None), self.label_of(arm))

    def text_of(self, arm: str) -> str:
        return next((a.text or "" for a in self.arms if a.id == arm), "")

    def form_of(self, arm: str) -> Form | None:
        return next((a.form for a in self.arms if a.id == arm), None)

    def question_label(self, k: str) -> str:
        """The label of a pool or task id, or the id itself."""
        return next((p.label for p in self.pools if p.id == k), next((x.label or x.id for x in self.tasks if x.id == k), k))


class JudgeInfo(Shape):
    verdict: str | None = None
    cost_usd: float | None = None
    error: str | None = None


class Call(Shape):
    """One line of calls.jsonl. Which of value, right, outcome and answer is present depends on the task's kind; a failed call has `error`, and one that failed from the outside has `failed_outside` and no `right`."""
    task: str
    arm: str
    repeat: int
    prompt: str | None = None
    reply: str | None = None
    value: Number | None = None
    right: bool | None = None          # none when the call failed from the outside: it is neither right nor wrong
    failed_outside: bool | None = None      # true when the model call failed on every attempt (a timeout, the CLI's own error): the call is left out of the means and counted
    outcome: Outcome | None = None
    answer: str | None = None
    error: str | None = None
    turns: int | None = None
    cost_usd: float | None = None
    attempts: int | None = None
    models: tuple[str, ...] = ()
    judge: JudgeInfo | None = None


class Range(Shape):
    """What a prediction says the measure will be: between two figures, or at least one, or at most one."""
    low: Number | None = None
    high: Number | None = None

    @model_validator(mode="after")
    def has_a_bound(self) -> Self:
        if self.low is None and self.high is None:
            raise ValueError("a range needs `low`, `high` or both")
        return self


class MeanAbout(Shape):
    measure: Literal["mean"]
    arm: str
    task: str                          # a task id or a pool id, as in trial.yaml


class DifferenceAbout(Shape):
    measure: Literal["difference"]     # the mean of `arm` minus the mean of `against`
    arm: str
    against: str
    task: str


class NoNumberAbout(Shape):
    measure: Literal["no_number"]      # the replies that gave no number in range


About = Annotated[MeanAbout | DifferenceAbout | NoNumberAbout, Field(discriminator="measure")]


class Needs(Shape):
    """What the run must have for the prediction to be testable: at least this many copies per version, or calls."""
    copies: int | None = None
    calls: int | None = None


class PredictionEntry(Shape):
    n: Annotated[int, Field(ge=1)]
    text: Text                         # as a person wrote it
    about: About
    range: Range
    needs: Needs = Needs()


class PredictionsFile(Shape):
    """predictions.yaml: committed before the run it speaks about, beside PREDICTIONS.md."""
    written: Text
    predictions: Annotated[tuple[PredictionEntry, ...], Field(min_length=1)]


def read_trial(text: str, where: str) -> Trial:
    """Read a trial.yaml. A file that does not fit stops the run with a message naming the file and the field."""
    try:
        return Trial.model_validate_json(json.dumps(yaml.safe_load(text)))      # the parsed file is a dictionary: read once, here, then typed
    except ValidationError as e:
        raise SystemExit(f"{where}: {explain(e)}")


def read_predictions(text: str, where: str) -> tuple[PredictionEntry, ...]:
    """Read a predictions.yaml; a file that does not fit stops the run with a message naming the file and the field."""
    try:
        return PredictionsFile.model_validate_json(json.dumps(yaml.safe_load(text))).predictions
    except ValidationError as e:
        raise SystemExit(f"{where}: {explain(e)}")


def read_calls(text: str, where: str) -> tuple[Call, ...]:
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip():
            try:
                out.append(Call.model_validate_json(line))
            except ValidationError as e:
                raise SystemExit(f"{where} line {i}: {explain(e)}")
    return tuple(out)
