"""Effects: one run of the `claude` command, and a receipt of what it did."""
import os
import signal
import subprocess
import tempfile
import time
import uuid
from datetime import datetime, timezone
from typing import Annotated, Literal

from base.shape import Field, Invalid, Json, Shape


class Request(Shape):
    prompt: str
    model: str
    tools: tuple[str, ...] = ()
    max_turns: int = 1
    system: str | None = None
    cwd: str | None = None      # None: a fresh empty folder
    timeout: int = 600


class Answered(Shape):
    tag: Literal["answered"] = "answered"
    text: str


class ReportedError(Shape):
    tag: Literal["reported_error"] = "reported_error"
    message: str
    kind: str | None


class TimedOut(Shape):
    tag: Literal["timed_out"] = "timed_out"
    seconds: int


class ProcessFailure(Shape):
    tag: Literal["process_failure"] = "process_failure"
    detail: str


class InvalidResponse(Shape):
    tag: Literal["invalid_response"] = "invalid_response"
    detail: str


Outcome = Annotated[Answered | ReportedError | TimedOut | ProcessFailure | InvalidResponse, Field(discriminator="tag")]      # `tag` makes a stored receipt read back as the same outcome


class Reading(Shape):
    """What the process returned, understood."""
    outcome: Outcome
    cost_usd: float | None = None
    turns: int | None = None
    models: tuple[str, ...] = ()


class Receipt(Shape):
    id: str
    started: datetime
    seconds: float
    request: Request
    command: tuple[str, ...]
    exit_code: int | None      # None: never started, or killed at the deadline
    stdout: str
    stderr: str
    outcome: Outcome
    cost_usd: float | None
    turns: int | None
    models: tuple[str, ...]


class Printed(Shape):
    """The fields read from the JSON the command prints; the rest is ignored."""
    model_config = {"extra": "ignore"}
    result: Json = None
    is_error: bool = False
    subtype: str | None = None
    num_turns: int | None = None
    total_cost_usd: float | None = None
    modelUsage: dict[str, Json] | None = None      # a dictionary because the command's own JSON is one; its keys are model names; null reads as no models


def _reading_of(printed: Printed, outcome: Outcome) -> Reading:
    return Reading(outcome=outcome, cost_usd=printed.total_cost_usd, turns=printed.num_turns, models=tuple(sorted(printed.modelUsage or {})))


def read(exit_code: int, stdout: str, stderr: str) -> Reading:
    """Decide the outcome, cost, turns and models from what the process returned."""
    try:
        printed: Printed | None = Printed.model_validate_json(stdout)
    except Invalid:
        printed = None
    if printed is None:
        if exit_code == 0:
            return Reading(outcome=InvalidResponse(detail="exit 0, but the output is not the command's JSON result: " + (stdout.strip()[:300] or "empty")))
        return Reading(outcome=ProcessFailure(detail=f"exit {exit_code}: " + ((stderr.strip() or stdout.strip())[:300] or "no output")))
    if printed.is_error or (printed.subtype or "").startswith("error"):      # the subtype says error even when is_error is false and the exit is 0
        return _reading_of(printed, ReportedError(message=printed.result if isinstance(printed.result, str) else "", kind=printed.subtype))
    if exit_code == 0:
        if isinstance(printed.result, str):
            return _reading_of(printed, Answered(text=printed.result))
        return _reading_of(printed, InvalidResponse(detail="exit 0, but the JSON result has no text `result`"))
    return _reading_of(printed, ProcessFailure(detail=f"exit {exit_code}: " + ((stderr.strip() or stdout.strip())[:300] or "no output")))


def command_of(r: Request) -> tuple[str, ...]:
    cmd = ["claude", "-p", r.prompt, "--model", r.model, "--max-turns", str(r.max_turns), "--output-format", "json",
           "--tools", ",".join(r.tools), "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence"]
    if r.tools:
        cmd += ["--allowedTools", ",".join(r.tools)]
    if r.system:
        cmd += ["--system-prompt", r.system]
    return tuple(cmd)


def run(request: Request) -> Receipt:
    """Run the command once and say what happened. Nothing the process does is raised."""
    cmd = command_of(request)
    started, t0 = datetime.now(timezone.utc), time.monotonic()
    exit_code: int | None = None
    out = err = ""
    with tempfile.TemporaryDirectory() as empty:
        try:
            proc = subprocess.Popen(cmd, cwd=request.cwd or empty, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, encoding="utf-8", errors="replace", start_new_session=True)
        except OSError as e:
            return receipt(request, cmd, started, t0, None, "", "", Reading(outcome=ProcessFailure(detail=f"could not start: {e}")))
        try:
            out, err = proc.communicate(timeout=request.timeout)
            exit_code = proc.returncode
            reading = read(exit_code, out, err)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)      # the command and everything it started
            out, err = proc.communicate()
            reading = Reading(outcome=TimedOut(seconds=request.timeout))
    return receipt(request, cmd, started, t0, exit_code, out, err, reading)


def receipt(request: Request, cmd: tuple[str, ...], started: datetime, t0: float, exit_code: int | None, out: str, err: str, reading: Reading) -> Receipt:
    return Receipt(id=uuid.uuid4().hex, started=started, seconds=time.monotonic() - t0, request=request, command=cmd, exit_code=exit_code, stdout=out, stderr=err,
                   outcome=reading.outcome, cost_usd=reading.cost_usd, turns=reading.turns, models=reading.models)
