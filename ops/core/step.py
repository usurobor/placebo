"""What a step is: an instruction, settings, an output type, a pure `verify` and a pure `render`. The loop in `loop.py` takes one of these and knows nothing else."""
from dataclasses import dataclass
from importlib.resources import files
from typing import Callable, Generic, Literal, TypeVar

from pydantic import JsonValue

from ops.core.shapes import Shape, Wire

Out = TypeVar("Out")
Ctx = TypeVar("Ctx")
Chk = TypeVar("Chk", bound=Shape)
Ren = TypeVar("Ren")


@dataclass(frozen=True)
class Accepted(Generic[Chk]):
    checked: Chk


@dataclass(frozen=True)
class Rejected:
    reason: str


@dataclass(frozen=True)
class Settings:
    model: str
    tools: tuple[str, ...] = ()
    max_turns: int = 1
    cwd: Literal["repo", "empty"] = "empty"      # `repo`: the model works in the repository; `empty`: in an empty folder, so it sees no project files
    system: str | None = None
    files: tuple[str, ...] = ()                  # repository files shown to the model after the instruction


@dataclass(frozen=True)
class Step(Generic[Out, Ctx, Chk, Ren]):
    name: str
    instruction: str
    settings: Settings
    output: Wire[Out]
    checked: type[Chk]
    verify: Callable[[Out, Ctx], Accepted[Chk] | Rejected]
    render: Callable[[Out, Chk, "Meta"], Ren]


def instruction(package: str) -> str:
    """The text of `instruction.md` that sits in a step's package."""
    return files(package).joinpath("instruction.md").read_text().strip()


class Meta(Shape):
    commit: str
    model: str
    turns: int
    cost: float
    attempts: int
    when: str


class Attempt(Shape):
    reply: str
    turns: int | None = None
    cost_usd: float | None = None
    models: tuple[str, ...] = ()
    error: str | None = None


class StepRecord(Shape):
    """Everything a step did, as stored in `record.jsonl`: the input, every raw reply, the output, what the check made of it, how it ended."""
    op: str
    input: str
    attempts: tuple[Attempt, ...]
    output: JsonValue = None
    checked: JsonValue = None
    meta: Meta | None = None
    error: str | None = None
    traceback: str | None = None
    triggered_by: JsonValue = None
    task: str | None = None
    arm: str | None = None
    repeat: int | None = None


@dataclass(frozen=True)
class Done(Generic[Ren]):
    record: StepRecord
    rendered: Ren


@dataclass(frozen=True)
class Failed:
    """The step did not finish: the model call failed, two replies were rejected, or a script raised (`record.traceback` is set)."""
    record: StepRecord
    error: str


def failure_text(rec: StepRecord) -> str:
    """What a person or an operation needs to recreate a failure, from the failed step's record alone."""
    tb = "\n".join((rec.traceback or "").strip().splitlines()[-30:])
    rejected = rec.attempts[-1].reply if rec.attempts else ""
    return (f"## The failure\n\n- Step: `{rec.op}`\n- Commit: {rec.meta.commit if rec.meta else 'unknown'}\n- Error: {rec.error or ''}\n\n"
            f"## The rejected output\n\n{rejected[:3000]}\n\n## The last 30 lines of the traceback\n\n{tb}\n")
