"""Pure: what a step is: the package of its instruction, settings, an output type, a pure `verify` and a pure `render`; and the pure parts of running one. The loop in `loop.py` takes a step and knows nothing else."""
import json
from dataclasses import dataclass
from typing import Callable, Generic, Literal, TypeVar

from pydantic import JsonValue

from core.commit import Rejected as Rejected      # re-exported: every import of it from here keeps working
from legacy.shapes import Shape, Wire
from legacy.tree import FileText

Out = TypeVar("Out")
Ctx = TypeVar("Ctx")
Chk = TypeVar("Chk", bound=Shape)
Ren = TypeVar("Ren")


@dataclass(frozen=True)
class Accepted(Generic[Chk]):
    checked: Chk


@dataclass(frozen=True)
class Settings:
    model: str = "sonnet"
    tools: tuple[str, ...] = ()
    max_turns: int = 1
    cwd: Literal["repo", "empty"] = "empty"      # `repo`: the model works in the repository; `empty`: in an empty folder, so it sees no project files
    system: str | None = None
    files: tuple[str, ...] = ()                  # repository files shown to the model after the instruction
    rounds: int = 2                              # model calls at most: each rejection is sent back with its reason
    call_attempts: int = 1                       # a call that fails from the outside (a timeout, the CLI's own error) is made again until this many attempts have been made in all


@dataclass(frozen=True)
class Step(Generic[Out, Ctx, Chk, Ren]):
    name: str
    package: str                                 # the package that holds the step's `instruction.md`
    settings: Settings
    output: Wire[Out]
    checked: type[Chk]
    verify: Callable[[Out, Ctx], Accepted[Chk] | Rejected]
    render: Callable[[Out, Chk, "Meta"], Ren]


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
    outside: bool = False      # True when the model call itself failed on every attempt: a fault of the outside world, not of the model's reply or of a script


def failure_text(rec: StepRecord) -> str:
    """What a person or an operation needs to recreate a failure, from the failed step's record alone."""
    tb = "\n".join((rec.traceback or "").strip().splitlines()[-30:])
    rejected = rec.attempts[-1].reply if rec.attempts else ""
    return (f"## The failure\n\n- Step: `{rec.op}`\n- Commit: {rec.meta.commit if rec.meta else 'unknown'}\n- Error: {rec.error or ''}\n\n"
            f"## The rejected output\n\n{rejected[:3000]}\n\n## The last 30 lines of the traceback\n\n{tb}\n")


def build_input(instruction: str, shown: str, files: tuple[FileText, ...], extra: str) -> str:
    parts = [instruction, shown, "## Your reply\n\nOne JSON value of the shape above, and nothing else: no code fence, no text before or after it."]
    parts += [f"## {f.path}\n\n{f.text.strip()}" for f in files]
    return "\n\n".join(parts + ([extra.strip()] if extra.strip() else []))


def retry_input(text: str, why: str) -> str:
    return text + f"\n\n## Your previous reply was rejected\n\n{why}\n\nReturn the corrected JSON value only."


def rerender(step: Step[Out, Ctx, Chk, Ren], rec: StepRecord) -> Ren:
    """Render again from a stored record, with no model."""
    assert rec.meta is not None
    out, why = step.output.read(json.dumps(rec.output))
    assert out is not None, why
    return step.render(out, step.checked.model_validate_json(json.dumps(rec.checked)), rec.meta)
